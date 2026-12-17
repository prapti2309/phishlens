"""Phase 4 Cross-Source Validation & Performance Benchmarking for PhishLens."""

import json
from pathlib import Path
import sys
import time
import tracemalloc

import pandas as pd
from sklearn.metrics import accuracy_score, average_precision_score, f1_score, precision_score, recall_score, roc_auc_score

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from src.config import PROCESSED_DATA_DIR
from src.predict import PhishLensPredictor
from src.train import build_pipeline


def eval_cross_source() -> dict:
    train_df = pd.read_csv(PROCESSED_DATA_DIR / "expanded_train.csv")
    test_df = pd.read_csv(PROCESSED_DATA_DIR / "expanded_test.csv")

    uci_train = train_df[train_df["source"] == "uci_sms"]
    sm_train = train_df[train_df["source"] == "smishing_dataset"]
    uci_test = test_df[test_df["source"] == "uci_sms"]
    sm_test = test_df[test_df["source"] == "smishing_dataset"]

    results = {}
    for name, tr_df, te_df in [
        ("train_uci_eval_smishing", uci_train, sm_test),
        ("train_smishing_eval_uci", sm_train, uci_test),
    ]:
        pipe = build_pipeline(c_value=5.0, class_weight="balanced")
        pipe.fit(tr_df["cleaned_text"].values, tr_df["label"].values)
        probs = pipe.predict_proba(te_df["cleaned_text"].values)[:, 1]
        preds = (probs >= 0.50).astype(int)
        y_true = te_df["label"].values
        results[name] = {
            "train_samples": int(len(tr_df)),
            "eval_samples": int(len(te_df)),
            "accuracy": round(float(accuracy_score(y_true, preds)), 4),
            "precision": round(float(precision_score(y_true, preds, zero_division=0)), 4),
            "recall": round(float(recall_score(y_true, preds, zero_division=0)), 4),
            "f1_score": round(float(f1_score(y_true, preds, zero_division=0)), 4),
            "roc_auc": round(float(roc_auc_score(y_true, probs)), 4),
            "pr_auc": round(float(average_precision_score(y_true, probs)), 4),
        }

    # Performance benchmark on production PhishLensPredictor
    tracemalloc.start()
    t0 = time.perf_counter()
    predictor = PhishLensPredictor()
    load_ms = round((time.perf_counter() - t0) * 1000.0, 2)
    _, peak_bytes = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    sample_msg = "Congratulations! You've won ₹50,000. Verify your bank account at http://bit.ly/3xWin"
    t1 = time.perf_counter()
    for _ in range(20):
        predictor.predict(sample_msg)
    pred_ms = round(((time.perf_counter() - t1) * 1000.0) / 20.0, 2)

    results["performance"] = {
        "model_version": predictor.model_version,
        "model_load_ms": load_ms,
        "single_prediction_ms": pred_ms,
        "peak_load_memory_mb": round(peak_bytes / (1024 * 1024), 2),
    }
    print(json.dumps(results, indent=2))
    return results


if __name__ == "__main__":
    eval_cross_source()
