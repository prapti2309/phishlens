# PhishLens — Staging Environment Variables

## GitHub Actions Secrets
- `CLOUDFLARE_API_TOKEN`
- `CLOUDFLARE_ACCOUNT_ID`

## Cloudflare Workers Staging Secrets (`wrangler secret put --env staging`)
- `BETTER_AUTH_SECRET` (32+ char random secret)
- `BETTER_AUTH_URL` (`https://phishlens-api-staging.<subdomain>.workers.dev`)
- `RESEND_API_KEY` (for email verification & password reset)

## Cloudflare Pages Staging Environment Variables
- `VITE_API_BASE_URL` (`https://phishlens-api-staging.<subdomain>.workers.dev`)
