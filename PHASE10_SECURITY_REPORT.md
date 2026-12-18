# PhishLens — Phase 10 Security Report

**Date:** 2026-12-18

- **Email Analyzer (`src/email_analyzer.py`):** 5 MB size cap, no attachment execution, no raw HTML rendering, `Authentication-Results` defaults to `"unknown"` when absent.
- **URL Intelligence (`src/url_inspector.py`):** 100% static; flags private/loopback/link-local IPs, Unicode lookalikes, embedded credentials, and non-standard ports without ever fetching URLs.
- **QR Scanner (`src/qr_scanner.py`):** 5 MB / 4096×4096 limits, format allowlist (`PNG`, `JPEG`, `WEBP`), never opens decoded URLs.
- **PDF Reports (`src/report_generator.py`):** Escapes/normalizes untrusted text; no embedded scripts.
- **Analytics & Feedback (`pages/10_Threat_Analytics.py`, `src/feedback.py`):** Strictly scoped by `user_id`; feedback is `review_status='pending'` and never auto-ingested into training.
