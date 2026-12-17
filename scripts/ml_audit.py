"""ML Reliability & Validation Audit script for PhishLens.

Performs dataset inspection, near-duplicate leakage checks, held-out test
evaluation, validation-set threshold comparison, probability calibration
evaluation, explainability decision-function verification, and generalisation
testing, saving all required artefacts to reports/.
"""

import json
from pathlib import Path
import sys

import joblib
from PIL import Image, ImageDraw
import numpy as np
import pandas as pd
from sklearn.calibration import calibration_curve
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import (
    accuracy_score,
    average_precision_score,
    brier_score_loss,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.metrics.pairwise import cosine_similarity

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from src.config import METADATA_PATH, MODEL_PATH, PROCESSED_DATA_DIR, RAW_DATA_DIR, REPORTS_DIR
from src.explainability import extract_model_contributions
from src.predict import PhishLensPredictor
from src.risk_scoring import calculate_risk
from src.url_inspector import inspect_urls


def check_dataset_and_leakage() -> dict:
    raw_path = RAW_DATA_DIR / "SMSSpamCollection.tsv"
    raw_df = pd.read_csv(
        raw_path, sep="\t", header=None, names=["raw_label", "text"], encoding="utf-8", on_bad_lines="skip"
    )
    train_df = pd.read_csv(PROCESSED_DATA_DIR / "train.csv")
    val_df = pd.read_csv(PROCESSED_DATA_DIR / "val.csv")
    test_df = pd.read_csv(PROCESSED_DATA_DIR / "test.csv")

    train_texts = set(train_df["cleaned_text"])
    val_texts = set(val_df["cleaned_text"])
    test_texts = set(test_df["cleaned_text"])

    # Near-duplicate check across train vs test using TF-IDF cosine >= 0.95
    vec = TfidfVectorizer(ngram_range=(1, 2), min_df=1)
    X_tr = vec.fit_transform(train_df["cleaned_text"])
    X_te = vec.transform(test_df["cleaned_text"])
    sim = cosine_similarity(X_te, X_tr)
    max_sims = sim.max(axis=1)
    near_dups_count = int((max_sims >= 0.95).sum())

    return {
        "raw_total": int(len(raw_df)),
        "raw_missing": int(raw_df.isna().sum().sum()),
        "raw_exact_duplicates": int(raw_df.duplicated(subset=["text"]).sum()),
        "dedup_total": int(len(train_df) + len(val_df) + len(test_df)),
        "train_test_exact_overlap": len(train_texts & test_texts),
        "train_val_exact_overlap": len(train_texts & val_texts),
        "val_test_exact_overlap": len(val_texts & test_texts),
        "test_train_near_duplicates_cos95": near_dups_count,
    }


def evaluate_model_and_calibration() -> dict:
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    pipeline = joblib.load(MODEL_PATH)
    meta = json.loads(METADATA_PATH.read_text(encoding="utf-8"))
    selected_thresh = float(meta["selected_threshold"])

    val_df = pd.read_csv(PROCESSED_DATA_DIR / "val.csv")
    test_df = pd.read_csv(PROCESSED_DATA_DIR / "test.csv")

    val_probs = pipeline.predict_proba(val_df["cleaned_text"].values)[:, 1]
    y_val = val_df["label"].values

    threshold_comparison = []
    for t in [0.30, 0.35, 0.40, 0.45, 0.50, 0.55, 0.60]:
        y_pred_v = (val_probs >= t).astype(int)
        threshold_comparison.append(
            {
                "threshold": t,
                "precision": round(float(precision_score(y_val, y_pred_v, zero_division=0)), 4),
                "recall": round(float(recall_score(y_val, y_pred_v, zero_division=0)), 4),
                "f1": round(float(f1_score(y_val, y_pred_v, zero_division=0)), 4),
            }
        )

    # Untouched test set evaluation
    test_probs = pipeline.predict_proba(test_df["cleaned_text"].values)[:, 1]
    y_test = test_df["label"].values
    y_pred = (test_probs >= selected_thresh).astype(int)

    cm = confusion_matrix(y_test, y_pred, labels=[0, 1])
    tn, fp, fn, tp = [int(x) for x in cm.ravel()]
    per_class = classification_report(y_test, y_pred, target_names=["Legitimate", "Spam/Scam"], output_dict=True)

    brier = round(float(brier_score_loss(y_test, test_probs)), 4)
    prob_true, prob_pred = calibration_curve(y_test, test_probs, n_bins=5, strategy="uniform")

    # Save test_predictions.csv
    pred_df = pd.DataFrame(
        {
            "text": test_df["text"],
            "true_label": y_test,
            "pred_prob": np.round(test_probs, 4),
            "pred_label": y_pred,
            "correct": (y_test == y_pred),
        }
    )
    pred_df.to_csv(REPORTS_DIR / "test_predictions.csv", index=False)

    # Save confusion_matrix.png using Pillow
    img = Image.new("RGB", (460, 320), color=(11, 13, 16))
    draw = ImageDraw.Draw(img)
    draw.text((120, 18), "PhishLens Test Set Confusion Matrix", fill=(243, 245, 247))
    draw.text((160, 55), "Pred Legit (0)", fill=(146, 155, 168))
    draw.text((295, 55), "Pred Scam (1)", fill=(146, 155, 168))
    draw.text((25, 125), "Actual Legit (0)", fill=(146, 155, 168))
    draw.text((25, 225), "Actual Scam (1)", fill=(146, 155, 168))
    cells = [
        ((150, 85, 275, 175), f"TN: {tn}", (25, 65, 80)),
        ((285, 85, 410, 175), f"FP: {fp}", (45, 30, 35)),
        ((150, 185, 275, 275), f"FN: {fn}", (45, 30, 35)),
        ((285, 185, 410, 275), f"TP: {tp}", (25, 65, 80)),
    ]
    for box, label, fill in cells:
        draw.rectangle(box, fill=fill, outline=(37, 45, 55), width=2)
        draw.text((box[0] + 35, box[1] + 38), label, fill=(243, 245, 247))
    img.save(REPORTS_DIR / "confusion_matrix.png")

    eval_payload = {
        "threshold": selected_thresh,
        "accuracy": round(float(accuracy_score(y_test, y_pred)), 4),
        "precision": round(float(precision_score(y_test, y_pred, zero_division=0)), 4),
        "recall": round(float(recall_score(y_test, y_pred, zero_division=0)), 4),
        "f1_score": round(float(f1_score(y_test, y_pred, zero_division=0)), 4),
        "roc_auc": round(float(roc_auc_score(y_test, test_probs)), 4),
        "pr_auc": round(float(average_precision_score(y_test, test_probs)), 4),
        "false_positive_rate": round(fp / (fp + tn), 4),
        "false_negative_rate": round(fn / (fn + tp), 4),
        "confusion_matrix": {"tn": tn, "fp": fp, "fn": fn, "tp": tp},
        "per_class": per_class,
        "brier_score": brier,
        "calibration_bins": {
            "prob_true": [round(float(x), 4) for x in prob_true],
            "prob_pred": [round(float(x), 4) for x in prob_pred],
        },
        "val_threshold_comparison": threshold_comparison,
    }
    (REPORTS_DIR / "model_evaluation.json").write_text(json.dumps(eval_payload, indent=2), encoding="utf-8")
    return eval_payload


def run_generalisation_and_explainability() -> list[dict]:
    predictor = PhishLensPredictor()
    samples = [
        ("Prize scam", "Congratulations! You've won ₹50,000. Claim your prize now at http://bit.ly/3xWin"),
        ("Banking impersonation", "HDFC Bank Alert: Your netbanking is blocked. Update KYC immediately: http://192.168.1.50/kyc"),
        ("Urgent account verification", "Urgent: Verify your account within 24 hours or it will be permanently suspended."),
        ("Delivery scam", "Your parcel could not be delivered due to incomplete address. Pay ₹15 fee at http://tinyurl.com/pkg99"),
        ("Legitimate bank notification", "Your A/c XX1234 is debited by INR 450.00 on 17-12-26 at Coffee Day. Avl Bal INR 12,400."),
        ("Legitimate delivery notification", "Your Amazon order #402-1234567 will be delivered today between 2 PM and 5 PM."),
        ("Normal personal communication", "Hey, are we still meeting for lunch at 1pm near the metro station?"),
        ("Promotional message", "Flat 40% off on winter jackets this weekend! Visit our store or reply STOP to opt out."),
        ("Misspelled phishing", "Congratulatoins! U have w0n a free iPh0ne! Cl1ck here to cl@im: http://rb.gy/free9"),
        ("Misleading URL", "Please review your invoice at https://paypal.com.verify-user-login.example.com/auth?token=abc"),
    ]
    results = []
    for category, msg in samples:
        pred = predictor.predict(msg)
        urls = inspect_urls(msg)
        risk = calculate_risk(pred, urls)
        pos, neg = extract_model_contributions(predictor.pipeline, msg, top_k=3)
        results.append(
            {
                "category": category,
                "message": msg,
                "label": pred.label,
                "prob": round(pred.probability, 4),
                "combined_score": risk.combined_score,
                "risk_band": risk.risk_band,
                "top_pos": [f"{f.feature} (+{f.contribution:.3f})" for f in pos],
                "top_neg": [f"{f.feature} ({f.contribution:.3f})" for f in neg],
            }
        )
    return results


if __name__ == "__main__":
    ds = check_dataset_and_leakage()
    ev = evaluate_model_and_calibration()
    gen = run_generalisation_and_explainability()
    print("DATASET_LEAKAGE:", json.dumps(ds, indent=2))
    print("EVAL_SUMMARY:", json.dumps({k: ev[k] for k in ["accuracy", "precision", "recall", "f1_score", "roc_auc", "pr_auc", "brier_score"]}, indent=2))
    print("GENERALISATION_COUNT:", len(gen))
    for g in gen:
        print(f"- [{g['category']}] -> {g['label']} (p={g['prob']}, combined={g['combined_score']}, {g['risk_band']})")
