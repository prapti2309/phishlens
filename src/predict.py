"""Prediction service for PhishLens."""

import json
from pathlib import Path
from typing import Any, Optional

import joblib

from src.config import METADATA_PATH, MODEL_PATH
from src.preprocessing import clean_text
from src.schemas import PredictionResult


class ModelNotLoadedError(RuntimeError):
    """Raised when the trained ML model or metadata cannot be loaded."""


class PhishLensPredictor:
    """Loads the trained Scikit-learn pipeline once and serves predictions."""

    def __init__(
        self,
        model_path: Path = MODEL_PATH,
        metadata_path: Path = METADATA_PATH,
    ) -> None:
        self.model_path = Path(model_path)
        self.metadata_path = Path(metadata_path)
        self.pipeline: Optional[Any] = None
        self.metadata: dict = {}
        self.threshold: float = 0.50
        self.model_version: str = "unknown"
        self._load()

    def _load(self) -> None:
        if not self.model_path.exists():
            raise ModelNotLoadedError(
                f"Model artefact not found at {self.model_path}. "
                "Run `python src/train.py` to train and save the model."
            )
        try:
            self.pipeline = joblib.load(self.model_path)
        except Exception as exc:
            raise ModelNotLoadedError(f"Failed to load model artefact: {exc}") from exc

        if self.metadata_path.exists():
            try:
                self.metadata = json.loads(self.metadata_path.read_text(encoding="utf-8"))
                self.threshold = float(self.metadata.get("selected_threshold", 0.50))
                self.model_version = str(self.metadata.get("model_version", "1.0.0"))
            except Exception:
                self.metadata = {}

    def predict(self, text: str) -> PredictionResult:
        """Run local ML inference on a single message."""
        if self.pipeline is None:
            raise ModelNotLoadedError("Model pipeline is not loaded.")

        cleaned = clean_text(text)
        prob = float(self.pipeline.predict_proba([cleaned])[0, 1])
        label = "Phishing / Scam" if prob >= self.threshold else "Legitimate"
        return PredictionResult(
            label=label,
            probability=prob,
            threshold=self.threshold,
            model_version=self.model_version,
        )
