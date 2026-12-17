# PhishLens — Phase 2: ML Reliability and Validation Audit

**Audit Date:** 2026-12-17  
**Model Version:** `1.0.0`  
**Status:** Functional MVP / Not Production-Ready

---

## 1. Dataset Investigation

- **Dataset Name & Source:** UCI SMS Spam Collection v.1 (Tiago A. Almeida & José María Gómez Hidalgo, UCI Machine Learning Repository).
- **Licence:** Creative Commons Attribution 4.0 International (CC BY 4.0).
- **Raw Records:** `5,572` total rows (`0` missing values, `403` exact raw text duplicates).
- **Deduplicated Records:** `5,158` unique messages after Unicode normalization and URL masking (`__URL__`).
  - **Legitimate (`0` / `ham`):** `4,516` (`87.55%`)
  - **Spam / Scam (`1` / `spam`):** `642` (`12.45%`)
- **Class Imbalance:** ~7.03:1 (Legitimate to Spam/Scam), addressed via `class_weight="balanced"` and stratified splitting.
- **Label Consistency:** `ham` represents normal personal/informational SMS; `spam` represents unsolicited commercial messages, prize scams, and phishing-style lures. Generic commercial spam is therefore grouped with credential/prize scams.

---

## 2. Data Leakage Investigation

- **Train / Val / Test Separation:** Stratified 70% / 15% / 15% split (`3,610` / `774` / `774`, `random_state=42`).
- **Exact Overlap Across Splits:** `0` exact overlaps between train/test, train/val, and val/test.
- **Vectorizer Fitting:** `TfidfVectorizer` (word `(1, 2)` and char_wb `(3, 5)`) is fitted strictly on `X_train` inside `sklearn.pipeline.Pipeline`.
- **Near-Duplicate Check:** Cosine similarity ($\ge 0.95$) between `test` and `train` identified `15` near-duplicate pairs (e.g., template-style messages with minor token differences).
- **Test-Set Independence:** Hyperparameters (`C=5.0`, `class_weight="balanced"`) and threshold (`0.40`) were selected exclusively on `val.csv`.

---

## 3. Model Evaluation (Held-Out Test Set, `n=774`)

- **Accuracy:** `0.9948`
- **Precision:** `0.9694`
- **Recall:** `0.9896`
- **F1-Score:** `0.9794`
- **ROC-AUC:** `0.9984`
- **PR-AUC:** `0.9935`
- **False Positive Rate (FPR):** `0.0044` (`3` false positives out of `678` legitimate)
- **False Negative Rate (FNR):** `0.0104` (`1` false negative out of `96` spam/scam)
- **Confusion Matrix:** `TN=675`, `FP=3`, `FN=1`, `TP=95` (saved in `reports/confusion_matrix.png`, full predictions in `reports/test_predictions.csv`, JSON in `reports/model_evaluation.json`).

### Probability Calibration
- **Brier Score (Test Set):** `0.0076`
- **Note:** Because `class_weight="balanced"` upweights the minority class, raw `predict_proba` outputs are shifted upward relative to true base-rate priors. They should be interpreted as **model confidence scores**, not calibrated real-world probabilities.

---

## 4. Generalisation Testing (10 Unseen Manual Messages)

| Category | Predicted Label | Model Prob | Combined Score | Risk Band | Assessment |
| :--- | :--- | :---: | :---: | :--- | :--- |
| Prize scam | Phishing / Scam | `0.9942` | `81.6` | High risk | Correct |
| Banking impersonation | Phishing / Scam | `0.8897` | `77.3` | High risk | Correct |
| Urgent account verification | Phishing / Scam | `0.4119` | `41.2` | Caution | Correct (borderline) |
| Delivery scam | Phishing / Scam | `0.6698` | `58.9` | Caution | Correct |
| Legitimate bank notification | Phishing / Scam | `0.4060` | `40.6` | Caution | **False Positive** (transactional digits/bank terms) |
| Legitimate delivery notification | Phishing / Scam | `0.6695` | `66.9` | High risk | **False Positive** (order/delivery phrasing overlaps with spam) |
| Normal personal communication | Legitimate | `0.0210` | `2.1` | Low risk | Correct |
| Promotional message | Phishing / Scam | `0.9120` | `91.2` | High risk | Expected (UCI `spam` includes marketing) |
| Misspelled phishing | Phishing / Scam | `0.9571` | `79.0` | High risk | Correct (char n-grams caught obfuscation) |
| Misleading URL | Phishing / Scam | `0.9031` | `73.7` | High risk | Correct |

---

## 5. Explainability Verification

- Per-message feature contributions are computed directly as `tfidf_value * coefficient` from the fitted `FeatureUnion` and `LogisticRegression` model.
- Positive and negative contributions are correctly signed and separated.
- Heuristic phrase highlights and URL structural warnings are explicitly separated from learned ML weights.

---

## 6. Identified Weaknesses & Recommended Fixes

1. **False Positives on Legitimate Transactional Alerts:** Because the UCI SMS dataset lacks modern legitimate bank/delivery notifications, transactional messages with order numbers or currency amounts are over-flagged. **Fix:** Augment training data with benign transactional SMS/email examples and recalibrate probabilities (e.g., `CalibratedClassifierCV` on validation data).
2. **Threshold Sensitivity:** `threshold=0.40` with `class_weight="balanced"` favors recall over precision on out-of-distribution transactional text. **Fix:** Evaluate `0.50`–`0.60` once transactional negatives are added.

---

## 7. Test Suite Execution

- Executed `.\.venv\Scripts\python.exe -m pytest -v`: **18 passed in 7.33s** (`0` failed, `0` skipped).
