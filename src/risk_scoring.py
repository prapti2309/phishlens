"""Risk scoring module for PhishLens."""

from typing import List

from src.config import CAUTION_MAX, LOW_RISK_MAX, TEXT_WEIGHT, URL_WEIGHT
from src.schemas import PredictionResult, RiskAssessment, URLInspectionResult


def get_risk_band(score: float) -> str:
    """Map a 0-100 threat score to application-defined heuristic risk bands."""
    if score <= LOW_RISK_MAX:
        return "Low risk"
    if score <= CAUTION_MAX:
        return "Caution"
    return "High risk"


def calculate_risk(
    prediction: PredictionResult,
    url_results: List[URLInspectionResult],
    text_weight: float = TEXT_WEIGHT,
    url_weight: float = URL_WEIGHT,
) -> RiskAssessment:
    """Compute text, URL, and combined threat scores.

    When no URLs are detected, url_score is explicitly None and the combined
    score reflects the text model alone rather than silently averaging in 0.
    """
    text_score = round(prediction.probability * 100.0, 1)

    if not url_results:
        combined = text_score
        return RiskAssessment(
            text_score=text_score,
            url_score=None,
            combined_score=combined,
            risk_band=get_risk_band(combined),
            has_urls=False,
            note="No URLs detected; combined score reflects text model analysis only.",
        )

    url_score = round(max(u.risk_score for u in url_results), 1)
    combined = round((text_weight * text_score) + (url_weight * url_score), 1)
    return RiskAssessment(
        text_score=text_score,
        url_score=url_score,
        combined_score=combined,
        risk_band=get_risk_band(combined),
        has_urls=True,
        note=None,
    )
