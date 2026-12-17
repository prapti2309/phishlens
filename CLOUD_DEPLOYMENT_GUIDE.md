# PhishLens — Cloud Deployment Guide (Streamlit Community Cloud + Supabase)

## 1. Prerequisites
- A public or private GitHub repository containing PhishLens (with `models/phishlens_pipeline.joblib` and `models/model_metadata.json` committed, or fetched at build time).
- A free [Supabase](https://supabase.com/) project.
- A free [Streamlit Community Cloud](https://share.streamlit.io/) account.

## 2. Supabase PostgreSQL Setup
1. Open the **SQL Editor** in your Supabase dashboard.
2. Run the migration script `migrations/001_init_analyses.sql` to create `public.analyses`, indexes, and Row Level Security (RLS) policies.
3. Copy your PostgreSQL connection string from **Project Settings -> Database -> Connection string (URI)** (use the Transaction/Session pooler URI for IPv4 compatibility).

## 3. Streamlit Community Cloud Setup
1. Connect your GitHub repository in Streamlit Community Cloud and set **Main file path** to `app.py`.
2. In **App Settings -> Secrets**, add:
   ```toml
   DATABASE_URL = "postgresql+psycopg://postgres.<project-ref>:<password>@aws-0-<region>.pooler.supabase.com:6543/postgres"
   ```
3. Never commit `.streamlit/secrets.toml` or database passwords to Git (already excluded in `.gitignore`).

## 4. Local Development
- When `DATABASE_URL` is not set, PhishLens automatically uses local SQLite (`phishlens.db`) with zero configuration.
