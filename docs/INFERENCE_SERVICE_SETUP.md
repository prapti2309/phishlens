# PhishLens — Inference Service Setup

- **Runtime:** Python 3.12 (`linux/amd64` Dockerfile in `services/inference/Dockerfile`).
- **Model Artefact:** `models/phishlens_pipeline.joblib` (`v2.0.0`, `threshold=0.55`, SHA-256 `DB98C2FC3DD2F97377041965133646E94C700C848BB8A2D1D04923B7A62757DA`).
- **Endpoints:**
  - `GET /health`
  - `GET /internal/v1/model-info`
  - `POST /internal/v1/predict`
- **Security:** Internal-only service; local dev binds to `127.0.0.1:8000`. Worker-to-container auth will be enforced via Cloudflare Containers private networking.
