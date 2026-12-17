"""Phase 5 Cross-Domain Robustness Engineering for PhishLens.

1. Compares UCI SMS vs Smishing_Dataset distributions (length, URL rate, class balance).
2. Exports cross-source errors to reports/cross_source_error_analysis.csv.
3. Compares feature configurations and training strategies (combined vs source-balanced)
   on expanded_val.csv, then evaluates on untouched expanded_test.csv.
"""

import json
from pathlib import Path
import sys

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
from src.config import PROCESSED_DATA_DIR, RANDOM_SEED, REPORTS_DIR
from src.train import build_pipeline


def dataset_comparison(train_df: pd.DataFrame) -> dict:
    stats = {}
    for src in ["uci_sms", "smishing_dataset"]:
        sub = train_df[train_df["source"] == src]
        urls = sub["cleaned_text"].str.contains("__URL__", regex=False).mean()
        stats[src] = {
            "count": int(len(sub)),
            "spam_rate": round(float(sub["label"].mean()), 4),
            "avg_char_len": round(float(sub["text"].str.len().mean()), 1),
            "avg_word_len": round(float(sub["text"].str.split().str.len().mean()), 1),
            "url_rate": round(float(urls), 4),
        }
    return stats


def export_cross_source_errors(train_df: pd.DataFrame, test_df: pd.DataFrame) -> int:
    uci_tr = train_df[train_df["source"] == "uci_sms"]
    sm_te = test_df[test_df["source"] == "smishing_dataset"]
    pipe = build_pipeline(c_value=5.0, class_weight="balanced")
    pipe.fit(uci_tr["cleaned_text"].values, uci_tr["label"].values)
    probs = pipe.predict_proba(sm_te["cleaned_text"].values)[:, 1]
    preds = (probs >= 0.50).astype(int)

    errors = []
    for idx, (text, y_true, y_pred, prob) in enumerate(zip(sm_te["text"], sm_te["label"], preds, probs)):
        if y_true != y_pred:
            err_type = "False Negative" if y_true == 1 else "False Positive"
            errors.append(
                {
                    "original_message": str(text)[:300],
                    "true_label": int(y_true),
                    "predicted_label": int(y_pred),
                    "model_score": round(float(prob), 4),
                    "dataset_source": "smishing_dataset",
                    "error_category": err_type,
                }
            )
    err_df = pd.DataFrame(errors[:500])  # cap at 500 representative errors
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    err_df.to_csv(REPORTS_DIR / "cross_source_error_analysis.csv", index=False)
    return len(errors)


def run_robustness_experiments() -> dict:
    train_df = pd.read_csv(PROCESSED_DATA_DIR / "expanded_train.csv")
    val_df = pd.read_csv(PROCESSED_DATA_DIR / "expanded_val.csv")
    test_df = pd.read_csv(PROCESSED_DATA_DIR / "expanded_test.csv")

    ds_stats = dataset_comparison(train_df)
    total_cross_errors = export_cross_source_errors(train_df, test_df)

    # Source-balanced sample weights: upweight uci_sms so both sources contribute equally
    n_uci = (train_df["source"] == "uci_sms").sum()
    n_sm = (train_df["source"] == "smishing_dataset").sum()
    src_weights = np.where(train_df["source"] == "uci_sms", n_sm / n_uci, 1.0)

    configs = [
        ("A_combined_default", build_pipeline((1, 2), (3, 5), 5.0, "balanced"), None),
        ("B_source_balanced", build_pipeline((1, 2), (3, 5), 5.0, "balanced"), src_weights),
        ("C_word_only_1_2", Pipeline([("features", TfidfVectorizer(ngram_range=(1, 2), min_df=2, sublinear_tf=True)), ("clf", LogisticRegression(C=5.0, class_weight="balanced", max_iter=1000, random_state=RANDOM_SEED, solver="liblinear"))]), None),
        ("D_char_only_3_5", Pipeline([("features", TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), min_df=3, sublinear_tf=True)), ("clf", LogisticRegression(C=5.0, class_weight="balanced", max_iter=1000, random_state=RANDOM_SEED, solver="liblinear"))]), None),
    ]

    val_results = []
    best_name, best_pipe, best_f1 = None, None, -1.0
    for name, pipe, weights in configs:
        if weights is not None:
            pipe.fit(train_df["cleaned_text"].values, train_df["label"].values, clf__sample_weight=weights)
        else:
            pipe.fit(train_df["cleaned_text"].values, train_df["label"].values)
        vp = pipe.predict_proba(val_df["cleaned_text"].values)[:, 1]
        vpred = (vp >= 0.55).astype(int)
        f1 = round(float(f1_score(val_df["label"].values, vpred)), 4)
        val_results.append(
            {
                "config": name,
                "val_precision": round(float(precision_score(val_df["label"].values, vpred)), 4),
                "val_recall": round(float(recall_score(val_df["label"].values, vpred)), 4),
                "val_f1": f1,
                "val_pr_auc": round(float(average_precision_score(val_df["label"].values, vp)), 4),
            }
        )
        if f1 > best_f1:
            best_f1 = f1
            best_name = name
            best_pipe = pipe

    # Evaluate best on untouched test set
    tp = best_pipe.predict_proba(test_df["cleaned_text"].values)[:, 1]
    tpred = (tp >= 0.55).astype(int)
    tn, fp, fn, tp_c = [int(x) for x in confusion_matrix(test_df["label"].values, tpred, labels=[0, 1]).ravel()]
    test_summary = {
        "best_config": best_name,
        "test_accuracy": round(float(accuracy_score(test_df["label"].values, tpred)), 4),
        "test_f1": round(float(f1_score(test_df["label"].values, tpred)), 4),
        "test_pr_auc": round(float(average_precision_score(test_df["label"].values, tp)), 4),
        "fp": fp,
        "fn": fn,
    }

    out = {
        "dataset_comparison": ds_stats,
        "cross_source_error_count": total_cross_errors,
        "val_results": val_results,
        "test_summary": test_summary,
    }
    print(json.dumps(out, indent=2))
    return out


if __name__ == "__main__":
    run_robustness_experiments()
