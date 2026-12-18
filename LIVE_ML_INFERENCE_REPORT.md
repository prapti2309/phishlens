# PhishLens — Live ML Inference & Evaluation Report

**Date:** 2026-12-18  
**Authoritative Model:** `models/phishlens_pipeline.joblib` (`v2.0.0`, `dataset_version: 2.0.0-expanded`, `73,078` samples, `threshold: 0.55`)

- **Inference Pipeline:** `PhishLensPredictor` (`src/predict.py`) loads `phishlens_pipeline.joblib` once via `@st.cache_resource`, preprocesses with `clean_text()`, runs `predict_proba()`, and applies `threshold=0.55`.
- **Evaluation Metrics:** Dynamically loaded in `pages/2_Model_Insights.py` from `models/model_metadata.json` (`Accuracy: 0.9838`, `Precision: 0.9854`, `Recall: 0.9761`, `F1: 0.9807`, `PR-AUC: 0.9964` on validation / `0.9963` on test).
- **Verified:** `test_production_model_is_expanded_v2` and `test_compute_metrics_formulas_and_zero_division` pass.
