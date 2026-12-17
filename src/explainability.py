"""Explainability engine for PhishLens using actual ML model evidence.

Distinguishes learned TF-IDF + Logistic Regression feature contributions
from manually programmed phrase and URL heuristics.
"""

import re
from typing import Any, List

import numpy as np

from src.preprocessing import clean_text
from src.schemas import (
    ExplanationResult,
    FeatureContribution,
    PredictionResult,
    RiskAssessment,
    URLInspectionResult,
)

# Heuristic suspicious phrases (distinct from learned ML weights)
SUSPICIOUS_PHRASE_PATTERNS = [
    r"\b(?:congratulations|you(?:'ve| have) won|winner|claim your prize|lottery|jackpot)\b",
    r"\b(?:verify your (?:account|bank|identity|kyc)|account (?:suspended|locked|compromised))\b",
    r"\b(?:urgent|immediately|act now|limited time|expires? (?:today|soon)|final notice)\b",
    r"\b(?:click (?:here|this link|below)|tap here|login now|update your details)\b",
    r"\b(?:free|cash prize|reward|gift card|wire transfer|otp|pin|cvv)\b",
]
_COMPILED_PHRASES = [re.compile(p, re.IGNORECASE) for p in SUSPICIOUS_PHRASE_PATTERNS]


def find_suspicious_phrases(text: str) -> List[str]:
    """Identify suspicious phrases in the original message via heuristic patterns."""
    found: List[str] = []
    seen_lower: set[str] = set()
    for pattern in _COMPILED_PHRASES:
        for match in pattern.finditer(text):
            phrase = match.group(0).strip()
            key = phrase.lower()
            if key not in seen_lower:
                seen_lower.add(key)
                found.append(phrase)
    return found


def extract_model_contributions(
    pipeline: Any,
    text: str,
    top_k: int = 6,
) -> tuple[List[FeatureContribution], List[FeatureContribution]]:
    """Compute per-message TF-IDF * LogisticRegression coefficient contributions."""
    cleaned = clean_text(text)
    features_union = pipeline.named_steps["features"]
    clf = pipeline.named_steps["clf"]

    X_vec = features_union.transform([cleaned])
    coefs = clf.coef_[0]
    feature_names = features_union.get_feature_names_out()

    # Only inspect non-zero features present in this message
    _, col_indices = X_vec.nonzero()
    pos_contribs: List[FeatureContribution] = []
    neg_contribs: List[FeatureContribution] = []

    for idx in col_indices:
        tfidf_val = float(X_vec[0, idx])
        coef_val = float(coefs[idx])
        contrib = tfidf_val * coef_val
        raw_name = str(feature_names[idx])
        # Strip FeatureUnion prefix for readability
        clean_name = raw_name.split("__", 1)[-1]
        fc = FeatureContribution(
            feature=clean_name,
            tfidf_value=round(tfidf_val, 4),
            coefficient=round(coef_val, 4),
            contribution=round(contrib, 4),
        )
        if contrib > 0:
            pos_contribs.append(fc)
        elif contrib < 0:
            neg_contribs.append(fc)

    pos_contribs.sort(key=lambda x: x.contribution, reverse=True)
    neg_contribs.sort(key=lambda x: x.contribution)  # most negative first
    return pos_contribs[:top_k], neg_contribs[:top_k]


def generate_explanation(
    pipeline: Any,
    text: str,
    prediction: PredictionResult,
    risk: RiskAssessment,
    url_results: List[URLInspectionResult],
) -> ExplanationResult:
    """Build a complete, non-LLM explanation from ML evidence and heuristics."""
    pos_features, neg_features = extract_model_contributions(pipeline, text)
    suspicious_phrases = find_suspicious_phrases(text)

    url_explanations: List[str] = []
    for u in url_results:
        if u.indicators:
            ind_names = ", ".join(ind.name for ind in u.indicators)
            url_explanations.append(f"`{u.hostname or u.url}` triggered: {ind_names}.")
        else:
            url_explanations.append(f"`{u.hostname or u.url}` triggered no structural warnings.")

    # Concise summary
    if risk.risk_band == "High risk":
        summary = (
            f"Classified as {prediction.label} with a {risk.combined_score}/100 threat score. "
            "Multiple learned text patterns and/or URL risk indicators align with known scam or phishing messages."
        )
        actions = [
            "Do not click any links or reply to the sender.",
            "Verify any claimed account, prize, or payment notice through an official app or website.",
            "Block or report the sender if this message was unsolicited.",
        ]
    elif risk.risk_band == "Caution":
        summary = (
            f"Classified as {prediction.label} with a {risk.combined_score}/100 threat score. "
            "Some suspicious signals were detected; treat the message with caution."
        )
        actions = [
            "Avoid clicking embedded links until you independently verify the sender.",
            "Check the domain name carefully for lookalike spelling or URL shorteners.",
        ]
    else:
        summary = (
            f"Classified as {prediction.label} with a {risk.combined_score}/100 threat score. "
            "No strong phishing or scam indicators were detected, though this is not a guarantee of safety."
        )
        actions = [
            "Remain cautious with unexpected requests for money, credentials, or personal data.",
        ]

    return ExplanationResult(
        positive_features=pos_features,
        negative_features=neg_features,
        suspicious_phrases=suspicious_phrases,
        url_explanations=url_explanations,
        summary=summary,
        recommended_actions=actions,
    )
