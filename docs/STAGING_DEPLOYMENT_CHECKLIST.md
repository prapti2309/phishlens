# PhishLens — Staging Deployment Checklist

Manual Cloudflare resources to create before first staging deploy:
1. Enable **Workers Paid plan ($5/mo)** for Cloudflare Containers.
2. `wrangler d1 create phishlens-db-staging` → update `database_id` in `apps/api/wrangler.jsonc`.
3. `wrangler r2 bucket create phishlens-reports-staging`.
4. `wrangler kv namespace create CACHE --env staging` → update `id` in `apps/api/wrangler.jsonc`.
5. `wrangler queues create phishlens-analysis-staging`.
6. Apply D1 migrations: `wrangler d1 migrations apply phishlens-db-staging --env staging --remote`.
7. Set secrets (`BETTER_AUTH_SECRET`, `BETTER_AUTH_URL`, `RESEND_API_KEY`) via `wrangler secret put --env staging`.
