"""Configuration constants for PhishLens."""

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
PROCESSED_DATA_DIR = DATA_DIR / "processed"

MODELS_DIR = BASE_DIR / "models"
MODEL_PATH = MODELS_DIR / "phishlens_pipeline.joblib"
METADATA_PATH = MODELS_DIR / "model_metadata.json"

REPORTS_DIR = BASE_DIR / "reports"
EVALUATION_REPORT_PATH = REPORTS_DIR / "evaluation.md"

DB_PATH = BASE_DIR / "phishlens.db"

# Input validation
MAX_INPUT_LENGTH = 10000
MIN_INPUT_LENGTH = 3

# Risk scoring weights (must sum to 1.0 when URL is present)
TEXT_WEIGHT = 0.70
URL_WEIGHT = 0.30

# Application-defined heuristic risk bands (0-100)
LOW_RISK_MAX = 29
CAUTION_MAX = 59
# 60-100 is High Risk

# Random seed for reproducibility
RANDOM_SEED = 42
