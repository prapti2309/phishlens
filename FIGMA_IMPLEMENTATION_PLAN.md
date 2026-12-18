# PhishLens — Figma-to-Code Implementation Plan

**Date:** 2026-12-18  
**Project Root:** `C:\Users\PRAPS\Desktop\phishlens`

---

## 1. Existing Application Structure
- **Entrypoint:** `app.py` (Analyse page)
- **Multipage Views:** `pages/1_History.py`, `pages/2_Model_Insights.py`, `pages/3_About.py`, `pages/4_Login.py`, `pages/5_Signup.py`, `pages/6_Account.py`
- **Core Backend (`src/`):**
  - `predict.py` (`PhishLensPredictor`, `v2.0.0` Logistic Regression + TF-IDF)
  - `url_inspector.py` (static URL extraction & heuristics)
  - `risk_scoring.py` (70:30 text/URL weighting, explicit no-URL handling)
  - `explainability.py` (per-message TF-IDF × coefficient contributions + heuristic phrase matching)
  - `database.py` / `database_interface.py` / `database_sqlite.py` / `database_postgres.py` (SQLite local + Supabase PostgreSQL cloud)
  - `auth.py` (Supabase GoTrue REST + Demo Mode)
  - `ui_theme.py` (Signal Noir 2.0 tokens & shared components)

## 2. Screens to Implement / Refine
1. **Application Shell:** Sidebar with PhishLens wordmark, `Analyse`, `History`, `Model Insights`, `About`, `Account`, `Settings`, `Sign out`, active/hover states, and compact user/model status.
2. **Analyse Experience:** Empty, input-filled, loading, Safe/Suspicious/High-risk results, expanded explanation, URL inspection details, character counter, Clear, Paste/sample demo, Analyse button.
3. **Demo Experiences:** Bank notification, Delivery notification, OTP message, Account verification message (clearly labelled as Demo, using real ML inference, never saved to personal history).
4. **History:** Search, classification filter, sorting, previews, risk indicators, timestamps, detail view, delete, clear confirmation.
5. **Model Insights:** Model/dataset version, sample count, Accuracy, Precision, Recall, F1, PR-AUC, Confusion Matrix, Model Comparison (`reports/updated_evaluation.json`), methodology.
6. **Account, About & Settings:** Account profile/security/privacy, About methodology/limitations, Settings (`pages/7_Settings.py`) with real supported controls (e.g., History limit / Demo mode toggle).
7. **Authentication Screens:** Login, Signup, Password recovery, Recovery confirmation, Email verification notice, Change password.

## 3. Preserved Functionality & Reusable Components
- **Preserved:** All ML inference (`v2.0.0`), URL heuristics, 70:30 risk scoring, explainability, SQLite/PostgreSQL abstraction, Supabase Auth, and all 21 pytest tests.
- **Reused:** `src/predict.py`, `src/url_inspector.py`, `src/risk_scoring.py`, `src/explainability.py`, `src/database*.py`, `src/auth.py`.
- **Rebuilt / Added:** `src/ui_theme.py` (exact Figma palette tokens `#0B0D10`, `#11151B`, `#171D25`, `#252D37`, `#36D6E5`, `#F1F5F9`, `#929EAD`, `#39C98A`, `#F2B84B`, `#F16B75` + responsive CSS), `pages/7_Settings.py`, and Demo category quick-load on `app.py`.
