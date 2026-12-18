# PhishLens — Migration Matrix

| Current Module / Page | Target Cloudflare Module | Notes |
| :--- | :--- | :--- |
| `app.py`, `pages/*`, `src/ui_theme.py` | `apps/web` (React + TS + Vite + Tailwind) | Signal Noir 2.0 Dark/Light/System |
| `src/auth.py`, `pages/4_Login.py`, `5_Signup.py`, `6_Account.py` | `apps/api` (Better Auth + Drizzle + D1) | Replaces Supabase GoTrue REST |
| `src/database*.py`, `src/feedback.py` | `apps/api` + Cloudflare D1 (`migrations/d1/`) | Enforces `user_id` server-side |
| `src/predict.py`, `preprocessing.py`, `explainability.py`, `url_inspector.py`, `risk_scoring.py` | `services/inference` (Cloudflare Container) | Preserves `phishlens_pipeline.joblib` `v2.0.0` |
| `src/email_analyzer.py`, `src/qr_scanner.py`, `src/report_generator.py` | `services/inference` + R2 private bucket | Server-side parsing & PDF generation |
| `extension/` | `extension/` (MV3) | Connects to `apps/api` REST endpoint |
