# PhishLens — Target Cloudflare Architecture

**Date:** 2026-12-18  
**Status:** Phase 0 Blueprint (Not Implemented)

---

## 1. Component Responsibilities
- **Frontend (`apps/web`):** React + TypeScript + Vite + Tailwind CSS (Signal Noir 2.0), served via Cloudflare Workers Static Assets.
- **Application API (`apps/api`):** Cloudflare Workers (Hono) acting as the authenticated API gateway, enforcing session ownership, rate limiting, and input validation.
- **Authentication:** Better Auth running inside the Worker with `@better-auth/drizzle-adapter` (`provider: "sqlite"`) backed by Cloudflare D1 (`nodejs_compat` enabled).
- **Database:** Cloudflare D1 (SQLite-compatible) storing `user`, `session`, `account`, `verification`, `analyses`, and `feedback` tables.
- **ML Inference (`services/inference`):** Python 3.12 FastAPI/Uvicorn service running inside **Cloudflare Containers** (`linux/amd64`, `basic` 1 GiB RAM or `standard-1` 4 GiB RAM), loading `models/phishlens_pipeline.joblib` (`v2.0.0`) once at container startup.
- **File Storage:** Cloudflare R2 (private bucket) for uploaded `.eml` files, QR images, and generated PDF threat reports, accessed exclusively via authenticated Worker routes.

## 2. Request & Data Flow
1. Browser sends authenticated request (HttpOnly session cookie) to **Workers API**.
2. Worker validates session via **Better Auth** (deriving `userId` server-side—never trusting client-supplied `user_id`).
3. For message/email/QR analysis, Worker calls **Cloudflare Container** (`POST /internal/v1/predict`) over private internal networking.
4. Container runs `clean_text()`, `phishlens_pipeline.joblib` (`predict_proba` + `threshold=0.55`), `extract_model_contributions()`, `inspect_urls()`, and `calculate_risk()`.
5. Worker persists the result to **D1** scoped to `userId` and returns JSON to the React UI.
