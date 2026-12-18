# PhishLens — Database & Authentication Migration

## 1. Proposed D1 Schema (SQLite-Compatible)
- Better Auth tables (`user`, `session`, `account`, `verification`) generated via `@better-auth/drizzle-adapter` (`provider: "sqlite"`).
- `analyses` table: `id INTEGER PRIMARY KEY AUTOINCREMENT`, `user_id TEXT NOT NULL`, `timestamp TEXT NOT NULL`, `original_input TEXT NOT NULL`, `classification TEXT NOT NULL`, `text_score REAL NOT NULL`, `url_score REAL`, `combined_score REAL NOT NULL`, `explanation_json TEXT NOT NULL`, `model_version TEXT NOT NULL`, indexed on `(user_id, id DESC)`.
- `feedback` table: `id INTEGER PRIMARY KEY AUTOINCREMENT`, `user_id TEXT NOT NULL`, `analysis_id INTEGER`, `category TEXT NOT NULL`, `explanation TEXT`, `created_at TEXT NOT NULL`, `review_status TEXT NOT NULL DEFAULT 'pending'`.

## 2. Better Auth on Cloudflare Workers
- Instantiate Better Auth per-request with `env.DB` (D1 binding), `nodejs_compat` flag in `wrangler.jsonc`, and `ipAddressHeaders: ["cf-connecting-ip"]`.
- **Ownership:** D1 has no PostgreSQL RLS; every Worker route must derive `userId` from `auth.api.getSession({ headers })` and filter all SQL queries by `WHERE user_id = ?`.
- **Email Delivery:** Requires an external transactional email provider (e.g., Resend) for verification & password reset emails.
