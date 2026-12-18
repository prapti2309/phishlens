# PhishLens — Phase 1 Test Report

**Date:** 2026-12-18

- **Original Baseline Suite (`.\.venv\Scripts\python.exe -m pytest -q`):** 34 passed.
- **Inference Service Tests (`.\.venv\Scripts\python.exe -m pytest services/inference/tests -q`):** 3 passed (SHA-256 check, `/health`, `/internal/v1/model-info`, `/internal/v1/predict`).
- **Frontend Build (`npm run build:web`):** TypeScript + Vite production build verified.
- **API Typecheck (`npm run typecheck:api`):** `tsc --noEmit` verified.
- **Local D1 Migration:** `wrangler d1 migrations apply phishlens-db-dev --local` verified.
