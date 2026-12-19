# PhishLens — Visual Comparison Report

**Date:** 2026-12-19  
**References:** `login nd registration.jpg`, `forget pw nd email verification.jpg`

- **Matched:** Deep obsidian `#090A0F` background, `#12141C` cards/sidebar, `#1E2230` borders, `#5B52F0` indigo/violet primary buttons & brand badge, split-screen `LoginPage.tsx` & `SignupPage.tsx`, centered `Forgot Password` card, and `Email Verification` / `Demo Mode` entry.
- **Remaining Differences:** Password strength meter bar and live `Sample Inspection Preview` card on the Login right pane are simplified to keep the bundle minimal; all core auth, analysis, history, email, QR, and analytics routes are preserved.
- **Verification:** `npm run build:web`, `npm run typecheck:api`, `npm --prefix apps/api test`, and `.\.venv\Scripts\python.exe -m pytest -q` all pass.
