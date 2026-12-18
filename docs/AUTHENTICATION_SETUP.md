# PhishLens — Authentication Setup (Better Auth)

- **Adapter:** `@better-auth/drizzle-adapter` (`provider: "sqlite"`) on Cloudflare D1 (`nodejs_compat` enabled).
- **Environment Variables (`apps/api/.dev.vars`):** `BETTER_AUTH_SECRET`, `BETTER_AUTH_URL`, `RESEND_API_KEY` (optional; email delivery is `NOT VERIFIED` locally without live Resend credentials).
- **Session Security:** HTTP-only cookies via Better Auth; no tokens stored in `localStorage` or `sessionStorage`.
