"""Phase 3 Model Comparison, Threshold & False-Positive Analysis for PhishLens."""

import json
from pathlib import Path
import sys
import time

import numpy as np
import pandas as pd
from sklearn.calibration import CalibratedClassifierCV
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
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import FeatureUnion, Pipeline
from sklearn.svm import LinearSVC

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from src.config import PROCESSED_DATA_DIR, RANDOM_SEED, REPORTS_DIR
from src.preprocessing import clean_text


def make_features() -> FeatureUnion:
    return FeatureUnion(
        [
            ("word_tfidf", TfidfVectorizer(ngram_range=(1, 2), min_df=2, max_df=0.95, sublinear_tf=True, strip_accents="unicode")),
            ("char_tfidf", TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), min_df=3, max_df=0.95, sublinear_tf=True)),
        ]
    )


def eval_model(name: str, pipe: Pipeline, X_test: np.ndarray, y_test: np.ndarray, threshold: float = 0.50) -> dict:
    t0 = time.perf_counter()
    probs = pipe.predict_proba(X_test)[:, 1]
    elapsed_ms = (time.perf_counter() - t0) * 1000.0
    preds = (probs >= threshold).astype(int)
    tn, fp, fn, tp = [int(x) for x in confusion_matrix(y_test, preds, labels=[0, 1]).ravel()]
    return {
        "model": name,
        "threshold": threshold,
        "accuracy": round(float(accuracy_score(y_test, preds)), 4),
        "precision": round(float(precision_score(y_test, preds, zero_division=0)), 4),
        "recall": round(float(recall_score(y_test, preds, zero_division=0)), 4),
        "f1_score": round(float(f1_score(y_test, preds, zero_division=0)), 4),
        "roc_auc": round(float(roc_auc_score(y_test, probs)), 4),
        "pr_auc": round(float(average_precision_score(y_test, probs)), 4),
        "false_positives": fp,
        "false_negatives": fn,
        "inference_ms_total": round(elapsed_ms, 2),
        "inference_ms_per_msg": round(elapsed_ms / len(X_test), 4),
    }


def run_experiments() -> dict:
    train_df = pd.read_csv(PROCESSED_DATA_DIR / "expanded_train.csv")
    val_df = pd.read_csv(PROCESSED_DATA_DIR / "expanded_val.csv")
    test_df = pd.read_csv(PROCESSED_DATA_DIR / "expanded_test.csv")

    X_train, y_train = train_df["cleaned_text"].values, train_df["label"].values
    X_val, y_val = val_df["cleaned_text"].values, val_df["label"].values
    X_test, y_test = test_df["cleaned_text"].values, test_df["label"].values

    models = {
        "LogisticRegression": Pipeline([("features", make_features()), ("clf", LogisticRegression(C=5.0, class_weight="balanced", max_iter=1000, random_state=RANDOM_SEED, solver="liblinear"))]),
        "MultinomialNB": Pipeline([("features", make_features()), ("clf", MultinomialNB(alpha=0.5))]),
        "LinearSVC_Calibrated": Pipeline([("features", make_features()), ("clf", CalibratedClassifierCV(LinearSVC(C=1.0, class_weight="balanced", random_state=RANDOM_SEED), cv=3))]),
    }

    results = []
    fitted = {}
    for name, pipe in models.items():
        pipe.fit(X_train, y_train)
        fitted[name] = pipe
        results.append(eval_model(name, pipe, X_test, y_test, threshold=0.50))

    # Validation threshold sweep on LogisticRegression
    lr_val_probs = fitted["LogisticRegression"].predict_proba(X_val)[:, 1]
    thresh_sweep = []
    for t in [0.35, 0.40, 0.45, 0.50, 0.55, 0.60]:
        p = (lr_val_probs >= t).astype(int)
        tn, fp, fn, tp = [int(x) for x in confusion_matrix(y_val, p, labels=[0, 1]).ravel()]
        thresh_sweep.append(
            {
                "threshold": t,
                "precision": round(float(precision_score(y_val, p, zero_division=0)), 4),
                "recall": round(float(recall_score(y_val, p, zero_division=0)), 4),
                "f1": round(float(f1_score(y_val, p, zero_division=0)), 4),
                "fp": fp,
                "fn": fn,
            }
        )

    # Check the 2 transactional notifications on expanded LR
    transactional = [
        "Your A/c XX1234 is debited by INR 450.00 on 17-12-26 at Coffee Day. Avl Bal INR 12,400.",
        "Your Amazon order #402-1234567 will be delivered today between 2 PM and 5 PM.",
    ]
    fp_check = []
    for msg in transactional:
        prob = float(fitted["LogisticRegression"].predict_proba([clean_text(msg)])[0, 1])
        fp_check.append({"message": msg, "expanded_lr_prob": round(prob, 4)})

    payload = {
        "model_comparison_test": results,
        "lr_val_threshold_sweep": thresh_sweep,
        "transactional_fp_check": fp_check,
    }
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    (REPORTS_DIR / "updated_evaluation.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(json.dumps(payload, indent=2))
    return payload


if __name__ == "__main__":
    run_experiments()
