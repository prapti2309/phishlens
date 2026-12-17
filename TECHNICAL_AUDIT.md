# PhishLens Technical Audit

**Audit Date:** 2026-12-17  
**Scope:** End-to-end audit of ML pipeline, evaluation, explainability, URL security, risk scoring, SQLite persistence, Streamlit frontend, and security/privacy.

---

## 1. Executive Summary & Overall Readiness

**Overall Project Readiness:** **Ready for MVP / Local Deployment**

All core components—data preparation, TF-IDF + Logistic Regression training, held-out test evaluation, static URL inspection, 70:30 risk scoring, non-LLM explainability, SQLite persistence, and the Signal Noir Streamlit interface—are implemented, functional, and verified by **18 passing pytest tests**.

---

## 2. Issues Discovered & Fixes Implemented

| # | Severity | Area | Issue Discovered | Files Affected | Fix Implemented |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | **Medium** | Security / XSS | `record['original_input']` was rendered inside `st.markdown(..., unsafe_allow_html=True)` without HTML escaping, allowing stored HTML/script tags in message history to render unescaped. | `pages/1_History.py` | Wrapped `record['original_input']` with `html.escape(...)`. Added `test_highlight_phrases_html_escapes_xss` in `tests/test_predict.py`. |
| 2 | **Low** | Explainability Clarity | Section C ("Suspicious evidence") highlighted heuristic phrases without explicitly noting they are rule-based rather than ML-generated. | `app.py` | Added a clear caption stating that highlighted phrases are matched by heuristic rules, separate from learned ML weights. |
| 3 | **Low** | Code Hygiene | Unused `col_view` column variable in `pages/1_History.py` and unused `inspect_urls` import in `tests/test_url_inspector.py`. | `pages/1_History.py`, `tests/test_url_inspector.py` | Removed unused column wrapper and unused import. |

---

## 3. Component-by-Component Verification

### 1. ML Pipeline
- **Dataset:** Public UCI SMS Spam Collection v.1 (`5,572` raw rows; `5,158` unique rows after cleaning and deduplication).
- **Leakage Prevention:** Exact duplicates on `cleaned_text` are removed before `train_test_split` (`stratify=df["label"]`, `random_state=42`).
- **TF-IDF Fitting:** Fitted strictly on `X_train` inside `sklearn.pipeline.Pipeline` (`FeatureUnion` of word n-grams `(1, 2)` and char_wb n-grams `(3, 5)`).
- **Inference:** `PhishLensPredictor` loads `models/phishlens_pipeline.joblib` once at startup via `@st.cache_resource` and runs `predict_proba` locally.

### 2. Model Evaluation
- **Validation vs. Test Separation:** Hyperparameters (`C=5.0`, `class_weight="balanced"`) and threshold (`0.40`) were selected on `val.csv` (`774` rows). `test.csv` (`774` rows) was evaluated once after selection.
- **Class Imbalance:** `4,516` Legitimate (~87.55%) vs. `642` Spam/Scam (~12.45%), handled with `class_weight="balanced"` and stratified splits.
- **Test Set Metrics (`models/model_metadata.json`):**
  - Accuracy: `0.9948` | Precision: `0.9694` | Recall: `0.9896` | F1-Score: `0.9794`
  - ROC-AUC: `0.9984` | PR-AUC: `0.9935`
  - Confusion Matrix: `TN=675`, `FP=3`, `FN=1`, `TP=95` (`FPR=0.0044`, `FNR=0.0104`)

### 3. Explainability
- `extract_model_contributions` computes exact per-message `tfidf_value * coefficient` from the fitted `FeatureUnion` and `LogisticRegression` model, separating positive (threat-increasing) and negative (threat-reducing) contributions.
- Heuristic phrase matching (`find_suspicious_phrases`) and URL heuristics are kept separate from learned ML weights.

### 4. URL Security
- Static inspection only (`urllib.parse` + `tldextract` + regex); submitted URLs are never opened, resolved, or fetched.
- Verified handling of IP hostnames, Punycode (`xn--`), URL shorteners, deep subdomains, excessive length, `@` symbols, percent-encoding, sensitive query parameters, missing HTTPS, multiple URLs, and malformed URLs.

### 5. Risk Scoring
- Verified `0.70 * text_score + 0.30 * url_score` when URLs are present.
- Verified explicit handling when no URL is detected (`url_score = None`, `combined_score = text_score`, explanatory note displayed).
- Heuristic bands (`0–29` Low risk, `30–59` Caution, `60–100` High risk) match the displayed verdict.

### 6. Database
- Parameterized SQLite queries (`?` placeholders) in `src/database.py` for insert, list, filter, get-by-ID, delete, and clear operations.

### 7. Security & Privacy
- Input length validation (`3` to `10,000` chars) enforced before inference.
- HTML escaping applied to user input in both `app.py` (`highlight_phrases_html`) and `pages/1_History.py` (`html.escape`).

---

## 4. Tests Executed

Command: `.\.venv\Scripts\python.exe -m pytest -v`  
Result: **18 passed in 7.33s** (`0` failed, `0` skipped)

- `tests/test_database.py` (1 test)
- `tests/test_predict.py` (8 tests, including missing model error, 6 end-to-end message scenarios, feature contribution sign checks, and XSS escaping)
- `tests/test_preprocessing.py` (2 tests)
- `tests/test_risk_scoring.py` (3 tests)
- `tests/test_url_inspector.py` (4 tests)

---

## 5. Remaining Limitations
- **Domain Scope:** Trained on short-form SMS messages; long-form corporate emails or novel zero-day phishing templates may have different feature distributions.
- **Static URL Inspection:** Without live DNS/WHOIS/reputation lookups (intentionally omitted for safety and offline privacy), newly registered malicious domains without lexical anomalies may score low on URL heuristics alone.
