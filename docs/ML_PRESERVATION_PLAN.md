# PhishLens — ML Preservation Plan

**Model Artefact:** `models/phishlens_pipeline.joblib` (`v2.0.0`, `dataset_version: 2.0.0-expanded`, `73,078` samples, `threshold: 0.55`).

## 1. Preservation Rules
- Do **not** replace with an LLM, Workers AI, or JavaScript reimplementation.
- Run Python 3.12 + `scikit-learn` + `numpy` + `scipy` + `joblib` inside **Cloudflare Containers** (`linux/amd64`, `basic` 1 GiB RAM).
- Load `phishlens_pipeline.joblib` once at container startup.

## 2. Internal Inference Contract
- `POST /internal/v1/predict` (accessible only from `apps/api` Worker)
- **Request:** `{ "text": "..." }`
- **Response:** `label`, `probability`, `threshold`, `model_version`, `risk` (`text_score`, `url_score`, `combined_score`, `risk_band`), `urls`, `explanation` (`positive_features`, `negative_features`, `suspicious_phrases`, `summary`, `recommended_actions`).

## 3. Numerical Parity Tests
- Assert exact class agreement, probability difference `< 1e-6`, identical `tfidf * coef_` top-k contributions, and identical URL heuristic scores between local `PhishLensPredictor` and the containerized service.
