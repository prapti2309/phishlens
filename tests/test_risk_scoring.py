"""Unit tests for risk scoring and missing URL handling."""

from src.risk_scoring import calculate_risk, get_risk_band
from src.schemas import PredictionResult, URLInspectionResult


def test_risk_bands():
    assert get_risk_band(0) == "Low risk"
    assert get_risk_band(29) == "Low risk"
    assert get_risk_band(30) == "Caution"
    assert get_risk_band(59) == "Caution"
    assert get_risk_band(60) == "High risk"
    assert get_risk_band(100) == "High risk"


def test_calculate_risk_without_urls():
    pred = PredictionResult(label="Phishing / Scam", probability=0.80, threshold=0.5, model_version="1.0.0")
    risk = calculate_risk(pred, [])
    assert risk.has_urls is False
    assert risk.url_score is None
    assert risk.text_score == 80.0
    assert risk.combined_score == 80.0
    assert risk.note is not None


def test_calculate_risk_with_urls():
    pred = PredictionResult(label="Phishing / Scam", probability=0.80, threshold=0.5, model_version="1.0.0")
    urls = [URLInspectionResult(url="http://bit.ly/1", hostname="bit.ly", scheme="http", risk_score=40.0)]
    risk = calculate_risk(pred, urls)
    assert risk.has_urls is True
    assert risk.url_score == 40.0
    assert risk.combined_score == round(0.7 * 80.0 + 0.3 * 40.0, 1)
