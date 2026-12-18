"""Unit tests for the PhishLens Python inference service."""

import hashlib
from pathlib import Path

from fastapi.testclient import TestClient

from services.inference.app.main import app

client = TestClient(app)


def test_model_sha256_preserved():
    model_path = Path("models/phishlens_pipeline.joblib")
    digest = hashlib.sha256(model_path.read_bytes()).hexdigest().upper()
    assert digest == "DB98C2FC3DD2F97377041965133646E94C700C848BB8A2D1D04923B7A62757DA"


def test_health_and_model_info():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["model_loaded"] is True

    info = client.get("/internal/v1/model-info")
    assert info.status_code == 200
    data = info.json()
    assert data["model_version"] == "2.0.0"
    assert data["threshold"] == 0.55


def test_predict_real_inference_and_validation():
    bad = client.post("/internal/v1/predict", json={"text": "  "})
    assert bad.status_code in (400, 422)

    res = client.post(
        "/internal/v1/predict",
        json={"text": "Congratulations! You've won ₹50,000. Claim at http://bit.ly/3xWin"},
    )
    assert res.status_code == 200
    body = res.json()
    assert body["model_version"] == "2.0.0"
    assert body["label"] == "Phishing / Scam"
    assert body["combined_score"] > 50
