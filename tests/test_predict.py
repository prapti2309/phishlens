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


def test_compute_metrics_formulas_and_zero_division():
    import numpy as np
    from src.train import compute_metrics

    y_true = np.array([0, 0, 1, 1])
    y_prob = np.array([0.1, 0.2, 0.8, 0.9])
    m = compute_metrics(y_true, y_prob, threshold=0.5)
    assert m["accuracy"] == 1.0
    assert m["precision"] == 1.0
    assert m["recall"] == 1.0
    assert m["f1_score"] == 1.0
    assert m["confusion_matrix"] == {"tn": 2, "fp": 0, "fn": 0, "tp": 2}

    # Zero-division handling when all predictions are negative
    m_zero = compute_metrics(y_true, np.array([0.1, 0.2, 0.3, 0.4]), threshold=0.9)
    assert m_zero["precision"] == 0.0
    assert m_zero["recall"] == 0.0
    assert m_zero["f1_score"] == 0.0


def test_theme_mode_persistence(tmp_path, monkeypatch):
    import streamlit as st
    import src.ui_theme as ui_theme

    prefs_file = tmp_path / ".phishlens_prefs.json"
    monkeypatch.setattr(ui_theme, "_PREFS_PATH", prefs_file)
    st.session_state.pop("theme_mode", None)

    assert ui_theme.get_theme_mode() == "Dark"
    for mode in ("Light", "System", "Dark"):
        ui_theme.set_theme_mode(mode)
        assert ui_theme.get_theme_mode() == mode
