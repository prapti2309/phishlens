# PhishLens — GitHub Staging Deployment Guide

- **Workflow:** `.github/workflows/staging.yml` triggers on push to `staging` branch only.
- **Model Packaging:** `.gitignore` explicitly allows `!models/phishlens_pipeline.joblib` (44.5 MB, SHA-256 `DB98C2FC3DD2F97377041965133646E94C700C848BB8A2D1D04923B7A62757DA`) so `services/inference/Dockerfile` can copy it reproducibly.
- **Frontend (Cloudflare Pages):** Build command `npm --prefix apps/web run build`, output directory `apps/web/dist`.
- **Workers API (`phishlens-api-staging`):** Deployed via `wrangler deploy --env staging`.
