"""Reproducible ML training and evaluation pipeline for PhishLens.

Selects hyperparameters and classification threshold on the validation set,
keeping the test set untouched until final evaluation.
"""

from datetime import datetime, timezone
import json
from pathlib import Path
import sys

import joblib
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    average_precision_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.pipeline import FeatureUnion, Pipeline

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from src.config import (
    EVALUATION_REPORT_PATH,
    METADATA_PATH,
    MODEL_PATH,
    MODELS_DIR,
    PROCESSED_DATA_DIR,
    RANDOM_SEED,
    REPORTS_DIR,
)

MODEL_NAME = "TF-IDF (Word 1-2 + Char 3-5) + LogisticRegression"
MODEL_VERSION = "2.0.0"
DATASET_VERSION = "2.0.0-expanded"


def build_pipeline(
    word_ngram_range: tuple[int, int] = (1, 2),
    char_ngram_range: tuple[int, int] = (3, 5),
    c_value: float = 2.0,
    class_weight: str | None = "balanced",
) -> Pipeline:
    """Build a Scikit-learn Pipeline with word+char TF-IDF and LogisticRegression."""
    features = FeatureUnion(
        [
            (
                "word_tfidf",
                TfidfVectorizer(
                    ngram_range=word_ngram_range,
                    min_df=2,
                    max_df=0.95,
                    sublinear_tf=True,
                    strip_accents="unicode",
                ),
            ),
            (
                "char_tfidf",
                TfidfVectorizer(
                    analyzer="char_wb",
                    ngram_range=char_ngram_range,
                    min_df=3,
                    max_df=0.95,
                    sublinear_tf=True,
                ),
            ),
        ]
    )
    clf = LogisticRegression(
        C=c_value,
        class_weight=class_weight,
        max_iter=1000,
        random_state=RANDOM_SEED,
        solver="liblinear",
    )
    return Pipeline([("features", features), ("clf", clf)])


def compute_metrics(y_true: np.ndarray, y_prob: np.ndarray, threshold: float) -> dict:
    """Compute classification and ranking metrics at a given probability threshold."""
    y_pred = (y_prob >= threshold).astype(int)
    cm = confusion_matrix(y_true, y_pred, labels=[0, 1])
    tn, fp, fn, tp = [int(x) for x in cm.ravel()]

    fpr = fp / (fp + tn) if (fp + tn) > 0 else 0.0
    fnr = fn / (fn + tp) if (fn + tp) > 0 else 0.0

    return {
        "accuracy": round(float(accuracy_score(y_true, y_pred)), 4),
        "precision": round(float(precision_score(y_true, y_pred, zero_division=0)), 4),
        "recall": round(float(recall_score(y_true, y_pred, zero_division=0)), 4),
        "f1_score": round(float(f1_score(y_true, y_pred, zero_division=0)), 4),
        "roc_auc": round(float(roc_auc_score(y_true, y_prob)), 4),
        "pr_auc": round(float(average_precision_score(y_true, y_prob)), 4),
        "false_positive_rate": round(float(fpr), 4),
        "false_negative_rate": round(float(fnr), 4),
        "confusion_matrix": {"tn": tn, "fp": fp, "fn": fn, "tp": tp},
        "threshold": round(float(threshold), 2),
    }


def train_and_evaluate() -> dict:
    """Run hyperparameter selection on val set, then evaluate once on test set."""
    train_df = pd.read_csv(PROCESSED_DATA_DIR / "expanded_train.csv")
    val_df = pd.read_csv(PROCESSED_DATA_DIR / "expanded_val.csv")
    test_df = pd.read_csv(PROCESSED_DATA_DIR / "expanded_test.csv")

    X_train, y_train = train_df["cleaned_text"].values, train_df["label"].values
    X_val, y_val = val_df["cleaned_text"].values, val_df["label"].values
    X_test, y_test = test_df["cleaned_text"].values, test_df["label"].values

    candidates = [
        {"word_ngram_range": (1, 2), "char_ngram_range": (3, 5), "c_value": 1.0, "class_weight": "balanced"},
        {"word_ngram_range": (1, 2), "char_ngram_range": (3, 5), "c_value": 2.0, "class_weight": "balanced"},
        {"word_ngram_range": (1, 2), "char_ngram_range": (3, 5), "c_value": 5.0, "class_weight": "balanced"},
        {"word_ngram_range": (1, 2), "char_ngram_range": (3, 5), "c_value": 2.0, "class_weight": None},
    ]

    best_score = -1.0
    best_cfg = None
    best_pipeline = None
    best_threshold = 0.50

    print("Running validation-set model selection...")
    for cfg in candidates:
        pipe = build_pipeline(**cfg)
        pipe.fit(X_train, y_train)
        val_probs = pipe.predict_proba(X_val)[:, 1]
        for thresh in [0.40, 0.45, 0.50, 0.55]:
            metrics = compute_metrics(y_val, val_probs, thresh)
            if metrics["f1_score"] > best_score:
                best_score = metrics["f1_score"]
                best_cfg = cfg
                best_pipeline = pipe
                best_threshold = thresh

    print(f"Selected config: {best_cfg} | threshold={best_threshold} | val F1={best_score:.4f}")

    # Final evaluation on untouched test set
    test_probs = best_pipeline.predict_proba(X_test)[:, 1]
    test_metrics = compute_metrics(y_test, test_probs, best_threshold)

    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    joblib.dump(best_pipeline, MODEL_PATH)

    class_dist = {
        "train_legitimate": int((y_train == 0).sum()),
        "train_phishing_scam": int((y_train == 1).sum()),
        "val_legitimate": int((y_val == 0).sum()),
        "val_phishing_scam": int((y_val == 1).sum()),
        "test_legitimate": int((y_test == 0).sum()),
        "test_phishing_scam": int((y_test == 1).sum()),
    }

    metadata = {
        "model_name": MODEL_NAME,
        "model_version": MODEL_VERSION,
        "dataset_version": DATASET_VERSION,
        "trained_at": datetime.now(timezone.utc).isoformat(),
        "dataset": "UCI SMS Spam Collection v.1 + Smishing_Dataset (deduplicated)",
        "total_samples": int(len(train_df) + len(val_df) + len(test_df)),
        "split_sizes": {
            "train": int(len(train_df)),
            "val": int(len(val_df)),
            "test": int(len(test_df)),
        },
        "class_distribution": class_dist,
        "hyperparameters": best_cfg,
        "selected_threshold": best_threshold,
        "test_metrics": test_metrics,
    }

    METADATA_PATH.write_text(json.dumps(metadata, indent=2), encoding="utf-8")

    cm = test_metrics["confusion_matrix"]
    report_md = f"""# PhishLens Model Evaluation Report

- **Model Version**: `{MODEL_VERSION}`
- **Trained At (UTC)**: `{metadata['trained_at']}`
- **Dataset**: {metadata['dataset']}
- **Total Deduplicated Samples**: {metadata['total_samples']} (Train: {len(train_df)}, Val: {len(val_df)}, Test: {len(test_df)})
- **Selected Threshold**: `{best_threshold}`

## Test Set Performance

| Metric | Value |
| :--- | :--- |
| Accuracy | {test_metrics['accuracy']:.4f} |
| Precision | {test_metrics['precision']:.4f} |
| Recall | {test_metrics['recall']:.4f} |
| F1-Score | {test_metrics['f1_score']:.4f} |
| ROC-AUC | {test_metrics['roc_auc']:.4f} |
| PR-AUC | {test_metrics['pr_auc']:.4f} |
| False Positive Rate (FPR) | {test_metrics['false_positive_rate']:.4f} |
| False Negative Rate (FNR) | {test_metrics['false_negative_rate']:.4f} |

## Confusion Matrix (Test Set)

| | Predicted Legitimate (0) | Predicted Phishing/Scam (1) |
| :--- | :---: | :---: |
| **Actual Legitimate (0)** | TN = {cm['tn']} | FP = {cm['fp']} |
| **Actual Phishing/Scam (1)** | FN = {cm['fn']} | TP = {cm['tp']} |
"""
    EVALUATION_REPORT_PATH.write_text(report_md, encoding="utf-8")
    print(f"Saved model to {MODEL_PATH}")
    print(f"Saved metadata to {METADATA_PATH}")
    print(f"Saved evaluation report to {EVALUATION_REPORT_PATH}")
    return metadata


if __name__ == "__main__":
    train_and_evaluate()
