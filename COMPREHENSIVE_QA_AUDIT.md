# PhishLens — Comprehensive QA Audit

**Date:** 2026-12-18  
**Scope:** Full-stack audit of ML inference, evaluation metrics, Light Mode readability, responsive layouts, and state/performance reliability.

---

## 1. ML Inference & Evaluation Metrics
- **Authoritative Model:** `models/phishlens_pipeline.joblib` (`v2.0.0`, `dataset_version: 2.0.0-expanded`, `73,078` deduplicated samples, `threshold: 0.55`).
- **Inference Pipeline:** `PhishLensPredictor` (`src/predict.py`) loads `phishlens_pipeline.joblib` once via `@st.cache_resource` in `app.py`, preprocesses via `clean_text()`, and runs `predict_proba()` + `threshold=0.55` without hardcoded predictions or LLM calls.
- **Model Insights:** `pages/2_Model_Insights.py` loads held-out test metrics dynamically from `models/model_metadata.json`.

## 2. Light Mode Root-Cause Findings
1. **Streamlit Native Widget Inheritance:** `.stApp` and `section[data-testid="stSidebar"]` used `--bg` and `--sidebar`, but Streamlit's internal markdown/headings (`h1..h4`, `p`, `label`, `span`), `stSelectbox`, `stRadio`, `stExpander`, `stDataFrame`, and `stAlert` still inherited dark-theme colors from `.streamlit/config.toml` (`base = "dark"`), causing white/light text on `#F6F8FA` / `#FFFFFF` backgrounds in Light Mode!
2. **Plotly Chart (`pages/2_Model_Insights.py`):** `paper_bgcolor="#0B0D10"`, `plot_bgcolor="#151A21"`, and `font=dict(color="#F3F5F7")` were hardcoded dark colors, making the Confusion Matrix dark-themed even in Light Mode.
3. **Hardcoded Badge/Highlight Colors:** `.sn-badge-*` and `.pl-highlight` used fixed dark-mode hex colors.

## 3. Responsive Layout Findings
- `st.columns(3)` / `st.columns(4)` stack on narrow viewports in Streamlit, but `max-width` container constraints, button touch targets (`min-height: 40px`), and `overflow-x: hidden` are needed to prevent horizontal overflow at `320px`–`430px`.
