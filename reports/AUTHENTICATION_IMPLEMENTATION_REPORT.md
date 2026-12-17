# PhishLens — Phase 9: Authentication & Account Experience Report

**Date:** 2026-12-17

---

## 1. Implemented Components
- **Auth & Session Module (`src/auth.py`):** Supabase GoTrue REST integration (`sign_in_with_password`, `sign_up_with_password`, `send_password_reset`, `update_password`, `sign_out`) plus `enable_demo_mode()` / `is_demo_mode()`.
- **Pages:**
  - `pages/4_Login.py`: Email/password sign-in, show/hide password, forgot-password recovery, Explore Demo button, and sign-up link.
  - `pages/5_Signup.py`: Email, password, confirm password, validation, and email-verification notice.
  - `pages/6_Account.py`: Profile (email, created_at, expandable User ID), Security (change password, sign out), and Privacy (clear history, delete account with `DELETE` confirmation).
- **Navigation & Guards (`src/ui_theme.py`, `app.py`, `pages/1_History.py`):**
  - Sidebar groups `WORKSPACE` (`Analyse`, `History`, `Model Insights`), `INFORMATION` (`About`), and `ACCOUNT` (`Account`, `Sign out`, or `Login` / `Sign up`).
  - Demo Mode runs real ML inference without saving to personal accounts.
  - `pages/1_History.py` blocks unauthenticated access when Supabase Auth is configured and scopes all queries to `user.user_id`.

## 2. Security Limitations
- Live Supabase Auth flows (registration, email verification, password reset, and account deletion on Supabase's `auth.users` table) require `SUPABASE_URL` and `SUPABASE_ANON_KEY` and were not exercised against a live remote Supabase project in this local environment.
- Deleting a user from Supabase `auth.users` requires a trusted server-side admin endpoint (not exposed to the client); `pages/6_Account.py` removes local/user-scoped analysis records and signs out the session.

## 3. Verification
- Executed `.\.venv\Scripts\python.exe -m pytest -v`: **21 passed** (`0` failed, `0` skipped).
