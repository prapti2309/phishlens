# PhishLens — Cloudflare Platform Feasibility

**Verified:** 2026-12-18 against `developers.cloudflare.com` and `better-auth.com`.

| Service | Plan Requirement | Role in PhishLens | Key Constraints |
| :--- | :--- | :--- | :--- |
| **Workers** | Free / Paid ($5/mo) | API gateway & React static assets | Requires `nodejs_compat` for Better Auth |
| **D1** | Free / Paid | Primary SQL database | SQLite-compatible; no RLS (enforce `user_id` in Worker) |
| **Containers** | **Workers Paid ($5/mo)** | Python 3.12 + `scikit-learn` inference | `basic` (1 GiB RAM) or `standard-1` (4 GiB RAM); 1–3s cold start |
| **R2** | Free tier (10 GB) | Private `.eml`, QR, and PDF storage | Accessed only via authenticated Worker routes |
| **KV** | Free / Paid | Optional non-authoritative cache | Eventual consistency; **do not** use for authoritative sessions |
| **Queues** | Workers Paid | Optional async PDF/email jobs | At-least-once delivery; requires idempotency |
