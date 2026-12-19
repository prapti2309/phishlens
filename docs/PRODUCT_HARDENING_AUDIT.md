# PhishLens — Product Hardening Audit (Phase 0)

**Date:** 2026-12-19  
**Branch:** `staging`  
**Deployed Staging:** `https://phishlens-staging.pages.dev` | `https://phishlens-api-staging.phishlens-api.workers.dev` | `https://phishlens-69my.onrender.com`

---

## 1. API Endpoint Permission Matrix (`apps/api/src/index.ts`)

| Endpoint | Current Auth | Intended Policy | Gap / Finding |
| :--- | :--- | :--- | :--- |
| `GET /api/health*` | Public | Public | Safe (no secrets exposed) |
| `POST /api/auth/*` | Public (Better Auth) | Public + Rate-limited | Needs KV rate limiting & live `BETTER_AUTH_SECRET` |
| `POST /api/v1/analyze/text` | Public | Public (rate-limited) + saves to D1 if authenticated | **Gap:** Does not persist authenticated user analyses to D1; no rate limiting |
| `POST /api/v1/analyze/email` | Public | Authenticated or rate-limited | **Gap:** Unauthenticated public abuse risk; no file size cap in Worker before forwarding |
| `POST /api/v1/analyze/qr` | Public | Authenticated or rate-limited | **Gap:** Unauthenticated public abuse risk; no file size cap in Worker before forwarding |
| `GET /api/v1/model/insights` | Public | Public | Safe |
| `GET/DELETE /api/v1/history*` | `requireSessionUser` (`401`) | Authenticated owner only | Verified `401`; needs live two-user D1 test |
| `GET /api/v1/analytics` | `requireSessionUser` (`401`) | Authenticated owner only | Verified `401` |
| `POST /api/v1/feedback` | `requireSessionUser` (`401`) | Authenticated owner only | Verified `401` |
| `GET/POST/DELETE /api/v1/reports/*` | `requireSessionUser` (`401`) | Authenticated owner only | **Gap:** `REPORTS_BUCKET` removed in ₹0 Free config -> returns `401`/`503` |

---

## 2. Critical & High Security Findings
1. **High — Missing Security Headers:** `apps/api/src/index.ts` does not set `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: strict-origin-when-cross-origin`, or `Strict-Transport-Security`.
2. **High — No Rate Limiting on Auth & Analysis Endpoints:** `/api/auth/*` and `/api/v1/analyze/*` lack KV-backed rate limiting against brute-force or inference flooding.
3. **High — `BETTER_AUTH_SECRET` Fallback:** `apps/api/src/auth.ts` falls back to `"dev-only-secret-change-in-production-32chars"` if `BETTER_AUTH_SECRET` is unset in staging.
4. **Medium — `POST /api/v1/analyze/text` Does Not Persist to D1:** Authenticated users' analyses are not saved to `analyses` in D1, so `History` and `Threat Analytics` remain empty.
5. **Medium — Missing Forgot/Reset Password & Email Verification UI:** `LoginPage.tsx` / `SignupPage.tsx` lack password recovery and verification-pending UI, and `RESEND_API_KEY` is not configured.

---

## 3. Prioritised Repair Plan
- **Phase 1 (Security):** Add security headers middleware, KV-backed IP rate limiting on `/api/auth/*` and `/api/v1/analyze/*`, and 5 MB Worker-level upload size guards.
- **Phase 2 (Auth & Persistence):** Persist authenticated `POST /api/v1/analyze/text` results to D1 (`createAnalysisRecord`) and add Forgot Password / Verification UI.
- **Phase 3 (Testing & Live Verification):** Add Vitest tests for security headers, rate limiting, and D1 persistence, then redeploy staging and verify live.
