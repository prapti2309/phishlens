# PhishLens — Repository Audit

**Date:** 2026-12-18  
**Repository:** `C:\Users\PRAPS\Desktop\phishlens`

---

## 1. Inventory Summary
- **Entrypoint & UI:** `app.py` (Analyse + Demo + PDF download), `pages/1_History.py` through `pages/10_Threat_Analytics.py` (10 multipage views), `src/ui_theme.py` (Signal Noir Dark/Light/System tokens).
- **ML & Pipeline (`src/`):** `config.py`, `schemas.py`, `preprocessing.py`, `train.py`, `predict.py`, `url_inspector.py`, `risk_scoring.py`, `explainability.py`.
- **Investigators & Reports (`src/`):** `email_analyzer.py`, `qr_scanner.py`, `report_generator.py`, `feedback.py`.
- **Database & Auth (`src/`):** `database_interface.py`, `database_sqlite.py`, `database_postgres.py`, `database.py`, `auth.py`, `migrations/001_init_analyses.sql`.
- **Model Artefacts (`models/`):** `phishlens_pipeline.joblib` (`v2.0.0`, 73,078 samples, `threshold=0.55`), `model_metadata.json`.
- **Browser Extension (`extension/`):** `manifest.json` (MV3, `activeTab` only), `popup.html`, `popup.js`.
- **Tests (`tests/`):** 7 test modules (`34` tests total).

## 2. Key Findings
- No credentials or secrets are tracked in Git (`.streamlit/secrets.toml`, `.env`, `*.db`, `.phishlens_prefs.json` are in `.gitignore`).
- `PhishLensPredictor` has zero dependency on Streamlit or training scripts; it can be lifted directly into a containerized FastAPI service.
