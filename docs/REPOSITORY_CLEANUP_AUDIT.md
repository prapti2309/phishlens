# PhishLens — Repository Cleanup Audit

**Date:** 2026-12-19  
**Branch:** `staging`

---

## 1. Summary
- **Files & Folders Inspected:** Full repository (`apps/web`, `apps/api`, `services/inference`, `src`, `pages`, `tests`, `migrations`, `docs`, `reports`, `scripts`, `models`).
- **Automatically Removed (Generated/Reproducible):** `.pytest_cache/`, `apps/web/dist/` (rebuilt during verification).
- **Model SHA-256 Preserved:** `DB98C2FC3DD2F97377041965133646E94C700C848BB8A2D1D04923B7A62757DA` (byte-for-byte unchanged).

## 2. Candidate Classification (Requiring User Approval Before Removal)

| File / Folder | Category | Action | Reason |
| :--- | :--- | :--- | :--- |
| `Screenshot 2026-12-18 161749.jpg` | Confirmed unused | **Candidate for removal (needs approval)** | Ad-hoc screenshot not referenced by app or docs |
| `phishlens_implementation_blueprint.md` | Obsolete documentation | **Candidate for removal (needs approval)** | Initial planning blueprint superseded by `docs/` |
| `app.py`, `pages/*`, `src/database*.py`, `src/auth.py` | Definitely required | **Keep** | Preserved Streamlit fallback & `services/inference` imports |
| `apps/web/`, `apps/api/`, `services/inference/`, `migrations/d1/` | Definitely required | **Keep** | Active Cloudflare Pages + Workers + Render staging stack |
| `models/phishlens_pipeline.joblib`, `models/model_metadata.json` | Definitely required | **Keep** | Production ML model `v2.0.0` |
