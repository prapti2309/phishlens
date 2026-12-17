"""Integration tests for ML prediction and explainability."""

import pytest

from src.config import MODEL_PATH
from src.explainability import generate_explanation
from src.predict import ModelNotLoadedError, PhishLensPredictor
from src.risk_scoring import calculate_risk
from src.url_inspector import inspect_urls


def test_missing_model_raises_error(tmp_path):
    with pytest.raises(ModelNotLoadedError):
        PhishLensPredictor(model_path=tmp_path / "missing.joblib")


@pytest.mark.skipif(not MODEL_PATH.exists(), reason="Trained model artefact not present yet")
@pytest.mark.parametrize(
    "message",
    [
        "Hey, are we still meeting for lunch at 1pm?",
        "50% off sale this weekend only! Reply STOP to opt out.",
        "Congratulations! You've won ₹50,000. Claim your prize now!",
        "Urgent: Verify your bank account immediately at http://192.168.1.10/login?verify=1",
        "Your package is waiting: https://bit.ly/3xTrackNow",
        "Multiple links: https://example.com and http://tinyurl.com/abc",
    ],
)
def test_end_to_end_prediction_and_explanation(message: str):
    predictor = PhishLensPredictor()
    pred = predictor.predict(message)
    urls = inspect_urls(message)
    risk = calculate_risk(pred, urls)
    expl = generate_explanation(predictor.pipeline, message, pred, risk, urls)

    assert pred.label in {"Phishing / Scam", "Legitimate"}
    assert 0.0 <= pred.probability <= 1.0
    assert 0.0 <= risk.combined_score <= 100.0
    assert expl.summary
    assert len(expl.recommended_actions) >= 1
    for fc in expl.positive_features:
        assert fc.contribution > 0
    for fc in expl.negative_features:
        assert fc.contribution < 0


def test_highlight_phrases_html_escapes_xss():
    from src.ui_theme import highlight_phrases_html

    rendered = highlight_phrases_html("<script>alert(1)</script> urgent!", ["urgent"])
    assert "<script>" not in rendered
    assert "&lt;script&gt;" in rendered
    assert '<span class="pl-highlight">urgent</span>' in rendered


@pytest.mark.skipif(not MODEL_PATH.exists(), reason="Trained model artefact not present yet")
def test_production_model_is_expanded_v2():
    predictor = PhishLensPredictor()
    assert predictor.model_version == "2.0.0"
    assert predictor.metadata.get("dataset_version") == "2.0.0-expanded"
    assert predictor.metadata.get("total_samples") == 73078
    assert predictor.threshold == 0.55
