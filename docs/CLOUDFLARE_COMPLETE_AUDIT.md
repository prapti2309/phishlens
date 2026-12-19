# PhishLens — Complete Cloudflare Deployment Audit (Clean-Slate Assessment)

**Audit Date:** 2026-12-18  
**Scope:** Audit-only assessment for a **Cloudflare Free plan only (₹0 additional spending)** clean-slate staging deployment.

---

## 1. Executive Summary
- **Zero-Cost Staging Achievability:** **Achievable with hybrid Python hosting.** Cloudflare Pages, Workers, D1, R2 (10 GB), and KV all have Free-tier allowances, **but** Cloudflare Containers and Cloudflare Queues require the **Workers Paid plan ($5/month)**. To maintain **₹0 spending**, the Python FastAPI inference service (`services/inference/`) must be hosted on a free external Python/Docker host (e.g., Render Free, Hugging Face Spaces, or Fly.io free allowance) rather than Cloudflare Containers, while `ANALYSIS_QUEUE` must be omitted or replaced with synchronous execution on the Free plan.
- **Critical Blockers Found:** 3 Critical, 4 High.

---

## 2. Repository Inventory (Cloudflare-Related Files)
Inspected **18** Cloudflare-related files across the repository (excluding `node_modules/` and `.venv/`):
- `apps/api/wrangler.jsonc`, `apps/api/package.json`, `apps/api/src/index.ts`, `apps/api/src/auth.ts`, `apps/api/src/db/schema.ts`, `apps/api/src/db/repository.ts`, `apps/api/.dev.vars.example`
- `apps/web/package.json`, `apps/web/vite.config.ts`, `apps/web/src/lib/api.ts`, `apps/web/src/lib/authClient.ts`
- `services/inference/Dockerfile`, `services/inference/requirements.txt`, `services/inference/app/main.py`
- `migrations/d1/0001_init_infra.sql`, `migrations/d1/0002_auth_and_app_tables.sql`
- `.github/workflows/staging.yml`
- `docs/GITHUB_STAGING_DEPLOYMENT.md`, `docs/STAGING_DEPLOYMENT_CHECKLIST.md`, `docs/STAGING_ENVIRONMENT_VARIABLES.md`, `docs/CLOUDFLARE_FEASIBILITY.md`, `CLOUD_DEPLOYMENT_GUIDE.md`

---

## 3. Existing Cloudflare Documentation Audit
- `docs/GITHUB_STAGING_DEPLOYMENT.md` & `docs/STAGING_DEPLOYMENT_CHECKLIST.md`: **Assumes Workers Paid plan ($5/mo)** for Cloudflare Containers and Queues; contains placeholder D1/KV IDs (`00000000-...`). Safe as a paid-plan reference, **not** for ₹0 Free-plan deployment.
- `CLOUD_DEPLOYMENT_GUIDE.md` & `CLOUD_READINESS_REPORT.md`: Legacy Streamlit + Supabase PostgreSQL guides; **disregard** for the Cloudflare React/Workers/D1 stack.

---

## 4. Current Architecture Assessment
- **Frontend (`apps/web/`):** React 19 + TypeScript + Vite (`dist/`). Uses `apiUrl()` in `src/lib/api.ts` (`VITE_API_BASE_URL`), though individual pages (`AnalysePage.tsx`, `HistoryPage.tsx`, `EmailAnalyzerPage.tsx`, `QRScannerPage.tsx`, `ThreatAnalyticsPage.tsx`, `ModelInsightsPage.tsx`) currently call relative `/api/...` directly instead of `apiUrl("/api/...")`.
- **API (`apps/api/`):** Hono Worker + Better Auth (`@better-auth/drizzle-adapter`, `drizzle-orm/d1`) + `nodejs_compat`.
- **Inference (`services/inference/`):** FastAPI + Uvicorn wrapping `models/phishlens_pipeline.joblib` (`v2.0.0`, `threshold=0.55`, SHA-256 `DB98C2FC3DD2F97377041965133646E94C700C848BB8A2D1D04923B7A62757DA`).

---

## 5. Frontend Deployment Assessment
- `npm --prefix apps/web run build` produces `apps/web/dist`.
- **Gap:** Pages call `fetch("/api/v1/...")` directly instead of `apiUrl("/api/v1/...")`, which will fail when Pages (`*.pages.dev`) and Workers (`*.workers.dev`) are on different origins in staging.

---

## 6. API Deployment Assessment
- `apps/api/wrangler.jsonc` defines `development`, `staging` (`phishlens-api-staging`), and `production`.
- **Gap:** `env.staging` lacks `INFERENCE_URL`, `BETTER_AUTH_URL`, and `BETTER_AUTH_SECRET`, and includes `queues.producers` which requires a paid plan.

---

## 7. Database and Storage Assessment
- `migrations/d1/0001_init_infra.sql` & `0002_auth_and_app_tables.sql` are SQLite-compatible and ready for D1.
- `d1_databases[].database_id` and `kv_namespaces[].id` are placeholders (`00000000-...`).

---

## 8. Python Inference Assessment
- `services/inference/Dockerfile` (`python:3.12-slim`, `linux/amd64`) is valid and copies `models/phishlens_pipeline.joblib`.
- **Blocker:** Cloudflare Containers requires **Workers Paid ($5/mo)**. For ₹0 Free-plan staging, host `services/inference` on a free external Docker/Python host.

---

## 9. ML Model Preservation Assessment
- `models/phishlens_pipeline.joblib` (`v2.0.0`, `threshold=0.55`, SHA-256 `DB98C2FC3DD2F97377041965133646E94C700C848BB8A2D1D04923B7A62757DA`) is byte-for-byte intact and `.gitignore` now allows `!models/phishlens_pipeline.joblib`.

---

## 10. GitHub Actions and CI/CD Assessment
- `.github/workflows/staging.yml` triggers only on `staging` branch (safe from accidental `main` production deploys).
- **Blockers:**
  1. `gh` OAuth token lacks `workflow` scope, blocking push of `.github/workflows/staging.yml`.
  2. `npm --prefix apps/web ci` / `npm --prefix apps/api ci` require `package-lock.json` to be committed and in sync.

---

## 11. Free Plan Compatibility Matrix

| Component | Free Plan Status | Notes |
| :--- | :--- | :--- |
| **Cloudflare Pages** | **Available on Free** | Unlimited static requests |
| **Cloudflare Workers** | **Available within Free quotas** | 100,000 req/day |
| **Cloudflare D1** | **Available within Free quotas** | 5 GB storage, 5M reads/day |
| **Cloudflare R2** | **Available within Free quotas** | 10 GB/month (requires card on file for R2 activation; verify in dashboard) |
| **Cloudflare KV** | **Available within Free quotas** | 100,000 reads/day |
| **Cloudflare Containers** | **Requires a paid plan** | Workers Paid ($5/mo) |
| **Cloudflare Queues** | **Requires a paid plan** | Workers Paid ($5/mo) |
| **GitHub Auto-Deploy** | **Available on Free** | Requires `workflow` OAuth scope |

---

## 12. Security and Environment Variables
- `BETTER_AUTH_SECRET`, `BETTER_AUTH_URL`, `INFERENCE_URL`, `RESEND_API_KEY` must be set via `wrangler secret put --env staging`.
- `ALLOWED_ORIGIN` must match the exact `https://phishlens-staging.pages.dev` origin with `credentials: true`.

---

## 13. Critical & High-Priority Blockers
1. **Critical:** Cloudflare Containers & Queues require Workers Paid ($5/mo) — incompatible with ₹0 Free plan (`apps/api/wrangler.jsonc`).
2. **Critical:** Placeholder D1 `database_id` and KV `id` (`00000000-...`) in `apps/api/wrangler.jsonc`.
3. **Critical:** Frontend pages use relative `/api/...` instead of `apiUrl()` (`VITE_API_BASE_URL`), breaking cross-origin Pages → Workers calls.
4. **High:** `gh` OAuth token lacks `workflow` scope to push `.github/workflows/staging.yml`.
5. **High:** `env.staging` in `wrangler.jsonc` is missing `INFERENCE_URL`.
6. **High:** `authClient.ts` uses `window.location.origin` instead of `API_BASE_URL` for cross-origin Better Auth cookies.
7. **High:** Live `RESEND_API_KEY` email delivery is `NOT VERIFIED`.

---

## 14. Outdated or Misleading Instructions
- `CLOUD_DEPLOYMENT_GUIDE.md` (Streamlit/Supabase) and `docs/STAGING_DEPLOYMENT_CHECKLIST.md` (assumes Workers Paid $5/mo).

---

## 15. Recommended Clean-Slate Architecture (₹0 Free Plan)
- **Frontend:** Cloudflare Pages (`apps/web/dist`) with `VITE_API_BASE_URL`.
- **API & Auth:** Cloudflare Workers Free (`phishlens-api-staging`) + Better Auth + D1 Free (`phishlens-db-staging`).
- **Python Inference:** Free external Docker/Python host (e.g., Render Free or Hugging Face Spaces) serving `services/inference/Dockerfile` over HTTPS, called by Workers via `INFERENCE_URL`.

---

## 16. New Deployment Roadmap (₹0)
- **Phase 0 (Done):** Clean-slate audit.
- **Phase 1:** Create free D1 & KV resources in Cloudflare; remove `queues` from `wrangler.jsonc` Free config.
- **Phase 2:** Update frontend `fetch()` & `authClient` to use `VITE_API_BASE_URL`, then deploy `apps/web/dist` to Cloudflare Pages.
- **Phase 3:** Deploy `phishlens-api-staging` to Workers Free.
- **Phase 4:** Apply D1 migrations remotely (`wrangler d1 migrations apply --remote`).
- **Phase 5:** Deploy `services/inference` to a free external Python host and set `INFERENCE_URL`.
- **Phase 6:** Set `BETTER_AUTH_SECRET`, `BETTER_AUTH_URL`, and `ALLOWED_ORIGIN`.
- **Phase 7:** Refresh `gh auth refresh -s workflow` and enable `.github/workflows/staging.yml`.
- **Phase 8:** End-to-end staging verification.

---

## 17. Pre-deployment Checklist
- [ ] Replace placeholder D1/KV IDs in `wrangler.jsonc`.
- [ ] Remove paid-only `queues` binding for Free-plan staging.
- [ ] Wire `apiUrl()` across all React pages and `authClient.ts`.
- [ ] Provision free external Python inference host and set `INFERENCE_URL`.
- [ ] Refresh GitHub CLI `workflow` scope (`gh auth refresh -s workflow`).

---

## 18. Final Recommendation
**First Action After Audit:** Create the free Cloudflare D1 database (`phishlens-db-staging`) and KV namespace, remove the paid-only `queues` binding from `env.staging` in `wrangler.jsonc`, and wire `apiUrl()` across `apps/web/src/pages/` so Pages and Workers can communicate cross-origin.
