# PhishLens — Email Security Investigation Centre Report

**Date:** 2026-12-18

- **Backend (`services/inference/app/main.py`):** Enriched `/internal/v1/email` using `src/email_analyzer.py`, `src/url_inspector.py`, `src/risk_scoring.py`, and `PhishLensPredictor` (`v2.0.0`, `threshold=0.55`).
- **Frontend (`apps/web/src/pages/EmailAnalyzerPage.tsx`):** Supports `.eml` upload and raw email/header paste, displaying header-reported SPF/DKIM/DMARC (`unknown` when absent), sender/Reply-To/Return-Path intelligence, embedded URLs (static only), and ML + heuristic risk breakdown.
- **Verification:** `npm run build:web`, `npm run typecheck:api`, `npm --prefix apps/api test`, and `.\.venv\Scripts\python.exe -m pytest -q` all pass.
