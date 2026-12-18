# PhishLens — Phase 3.1 Test Report

**Date:** 2026-12-18

- `npm run build:web`: Passed (`tsc -b && vite build`).
- `npm run typecheck:api`: Passed (`tsc --noEmit`).
- `npm --prefix apps/api test`: 3 Vitest tests passed (`/api/health`, input validation, 503 when `INFERENCE_URL` missing).
- `.\.venv\Scripts\python.exe -m pytest -q`: 37 passed (`34` original + `3` inference service tests).
