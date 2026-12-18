# PhishLens — Cloudflare Environment Setup

- **D1 (`DB`):** Placeholder ID `00000000-0000-0000-0000-000000000000` in `apps/api/wrangler.jsonc` for local emulation. Replace with `wrangler d1 create phishlens-db` ID for production.
- **R2 (`REPORTS_BUCKET`):** Private bucket binding `phishlens-reports-dev` (no public access).
- **KV (`CACHE`):** Placeholder ID for non-authoritative caching only (never authoritative sessions).
- **Queues (`ANALYSIS_QUEUE`):** Producer binding `phishlens-analysis-dev`.
- **Production Secrets:** Set via `wrangler secret put` in future deployment phases; never commit `.dev.vars`.
