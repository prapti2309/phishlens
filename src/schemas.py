"""Data schemas and typed structures for PhishLens."""

from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class URLIndicator:
    name: str
    description: str
    severity: str  # "weak", "moderate", "strong"
    score_contribution: float


@dataclass
class URLInspectionResult:
    url: str
    hostname: str
    scheme: str
    risk_score: float  # 0 to 100
    indicators: List[URLIndicator] = field(default_factory=list)
    is_malformed: bool = False


@dataclass
class FeatureContribution:
    feature: str
    tfidf_value: float
    coefficient: float
    contribution: float  # tfidf_value * coefficient


@dataclass
class PredictionResult:
    label: str  # "Phishing / Scam" or "Legitimate"
    probability: float  # 0.0 to 1.0
    threshold: float
    model_version: str


@dataclass
class RiskAssessment:
    text_score: float  # 0 to 100
    url_score: Optional[float]  # 0 to 100, or None if no URL detected
    combined_score: float  # 0 to 100
    risk_band: str  # "Low risk", "Caution", "High risk"
    has_urls: bool
    note: Optional[str] = None


@dataclass
class ExplanationResult:
    positive_features: List[FeatureContribution]  # signals increasing threat
    negative_features: List[FeatureContribution]  # signals reducing threat
    suspicious_phrases: List[str]
    url_explanations: List[str]
    summary: str
    recommended_actions: List[str]


@dataclass
class AnalysisResponse:
    input_text: str
    prediction: PredictionResult
    risk: RiskAssessment
    urls: List[URLInspectionResult]
    explanation: ExplanationResult
    timestamp: str
    record_id: Optional[int] = None
