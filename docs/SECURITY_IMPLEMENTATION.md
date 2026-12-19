# PhishLens — Security Implementation Report

**Date:** 2026-12-19

- **Security Headers (`apps/api/src/index.ts`):** Added `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: strict-origin-when-cross-origin`, and `Strict-Transport-Security`.
- **KV Rate Limiting (`checkRateLimit`):** Enforces per-IP rate limits (`20/min` on `POST /api/auth/*`, `30/min` on `POST /api/v1/analyze/*`) using `c.env.CACHE` (`429 Too Many Requests`).
- **Upload Size Guards:** Enforces 5 MB (`413 Payload Too Large`) in the Worker before forwarding `.eml` or QR images to `INFERENCE_URL`.
- **Authenticated D1 Persistence:** `POST /api/v1/analyze/text` now persists results to D1 `analyses` scoped to `session.user.id` when authenticated.
