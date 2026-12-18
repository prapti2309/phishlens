# PhishLens — Security Migration Plan

- **Authentication & BOLA:** Every protected Worker endpoint must verify the Better Auth session cookie and scope D1/R2 operations to `session.user.id`. Never accept `user_id` from request bodies/query params.
- **XSS & Injection:** React escapes JSX by default; use parameterized Drizzle/D1 queries (`eq(analyses.userId, userId)`).
- **SSRF & File Safety:** Keep URL inspection 100% static in `services/inference`; enforce 5 MB upload limits for `.eml` and QR images; never execute attachments or open decoded URLs.
- **Feedback Governance:** Feedback defaults to `review_status='pending'` and never auto-ingests into training data.
- **Secrets:** Store `BETTER_AUTH_SECRET` and email API keys via `wrangler secret put`; never commit `.dev.vars`.
