"""Numerical parity tests comparing PhishLensPredictor vs FastAPI inference service."""

import hashlib
from pathlib import Path

from fastapi.testclient import TestClient

from services.inference.app.main import app
from src.predict import PhishLensPredictor

client = TestClient(app)

CORPUS = [
    "Hey, are we still meeting for lunch at 1pm?",
    "Congratulations! You've won ₹50,000. Claim at http://bit.ly/3xWin",
    "Urgent: Verify your bank account at http://8.8.8.8/login?verify=1",
    "Your parcel could not be delivered. Pay fee at http://tinyurl.com/pkg99",
    "Unicode test: café résumé naïve — https://example.com",
]


def test_numerical_parity_with_original_predictor():
    predictor = PhishLensPredictor()
    for text in CORPUS:
        orig = predictor.predict(text)
        resp = client.post("/internal/v1/predict", json={"text": text})
        assert resp.status_code == 200
        data = resp.json()
        assert data["label"] == orig.label
        assert abs(data["probability"] - orig.probability) < 1e-6
        assert data["threshold"] == orig.threshold == 0.55
        assert data["model_version"] == orig.model_version == "2.0.0"


def test_model_sha256_unchanged():
    digest = hashlib.sha256(Path("models/phishlens_pipeline.joblib").read_bytes()).hexdigest().upper()
    assert digest == "DB98C2FC3DD2F97377041965133646E94C700C848BB8A2D1D04923B7A62757DA"
