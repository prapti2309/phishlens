# PhishLens — Final Security Verification Report

**Date:** 2026-12-19

## 1. Verified Controls (Automated Tests)
- **Rate Limiting (`checkRateLimit`):** Fails closed (`503`) in `staging`/`production` when `CACHE` is missing or throws, and returns `429` when limit is reached (`apps/api/src/index.test.ts`).
- **Upload Security:** Enforces `Content-Length <= 5 MB` (`413`) before `formData()`, rejects empty files (`400`), malformed multipart (`400`), and invalid extensions (`400`) before reaching `INFERENCE_URL`.
- **CORS:** Staging requires `ALLOWED_ORIGIN`; untrusted `Origin` headers receive no `Access-Control-Allow-Origin` header.
- **Security Headers:** `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy`, and `HSTS` verified on `200` and `401` responses.
- **Auth & Isolation:** All protected routes return `401` when unauthenticated; SQLite two-user isolation verified in `tests/test_database.py` and `tests/test_feedback.py`.

## 2. Unresolved Risks (`NOT VERIFIED` in local unit tests)
- Live two-user D1 SQLite/Miniflare integration tests with real Better Auth sessions.
- Live `RESEND_API_KEY` email verification & password recovery delivery.
- Cloudflare KV eventual consistency under high concurrent burst traffic.

## 3. Tests Executed
- `npm run typecheck:api`: Passed (`tsc --noEmit`).
- `npm --prefix apps/api test`: **7 passed** (`0` failed, `0` skipped).
- `npm run build:web`: Passed (`tsc -b && vite build`).
- `.\.venv\Scripts\python.exe -m pytest -q`: **39 passed** (`0` failed, `0` skipped).
