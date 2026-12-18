# PhishLens — API Contract (`v1`)

## Endpoints
- `GET /api/health` → `{ status, service, version, environment }`
- `GET /api/health/inference` → `{ status, service, details? }`
- `POST /api/v1/analyze/text` (alias `POST /api/analyse`)
  - Request: `{ "text": string (3..10000 chars) }`
  - Response: `{ label, probability, threshold, model_version, text_score, url_score, combined_score, risk_band, suspicious_phrases }`
- `GET /api/v1/model/insights` (alias `GET /api/model-insights`)
  - Response: `{ model_version, model_loaded, threshold, model_type }`
