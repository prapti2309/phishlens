"""Singleton model loader wrapping src.predict.PhishLensPredictor."""

from pathlib import Path
import sys
from typing import Optional

ROOT_DIR = Path(__file__).resolve().parents[3]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from src.predict import ModelNotLoadedError, PhishLensPredictor

_predictor: Optional[PhishLensPredictor] = None
_load_error: Optional[str] = None


def get_predictor() -> PhishLensPredictor:
    global _predictor, _load_error
    if _predictor is None:
        try:
            _predictor = PhishLensPredictor()
            _load_error = None
        except ModelNotLoadedError as exc:
            _load_error = str(exc)
            raise
    return _predictor


def get_load_status() -> tuple[bool, Optional[str]]:
    try:
        get_predictor()
        return True, None
    except Exception as exc:
        return False, str(exc)
