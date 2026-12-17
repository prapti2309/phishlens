# PhishLens — Phase 8: Database Security Audit

**Date:** 2026-12-17

---

## 1. Row Level Security (RLS) & Direct SQLAlchemy Connections
- **RLS Policies (`migrations/001_init_analyses.sql`):** `ALTER TABLE public.analyses ENABLE ROW LEVEL SECURITY;` is enabled with `SELECT`, `INSERT`, and `DELETE` policies checking `auth.uid()::text = user_id`.
- **Critical Architectural Finding:** When connecting directly via SQLAlchemy using the `postgres` superuser/owner role (`DATABASE_URL`), **PostgreSQL bypasses RLS by default** (`BYPASSRLS`), and `auth.uid()` is `NULL` unless a Supabase JWT claim (`request.jwt.claims`) is set on the session.
- **Required Cloud Mitigation:** Before enabling multi-user cloud access, either:
  1. Connect using a non-superuser role without `BYPASSRLS` and set `SET LOCAL request.jwt.claims` per transaction, **or**
  2. Enforce `user_id` server-side in every query **and** require authenticated `user_id` (non-null) in `app.py` / `pages/1_History.py`.
- **Live RLS Verification Status:** **Not verified against a live Supabase instance** (no remote credentials provisioned in this local environment).

## 2. Connection Security & SQL Parameterization
- **SQL Parameterization:** All queries in `src/database_sqlite.py` and `src/database_postgres.py` use parameterized placeholders (`?` and `:param`), preventing SQL injection.
- **Secret Management:** `DATABASE_URL` is read from `os.environ` or `st.secrets` and never logged or exposed to browser-side code. `.streamlit/secrets.toml` and `.env` are excluded in `.gitignore`.
- **Pooling:** `PostgresDatabase` uses `pool_pre_ping=True`.
