# PhishLens — ML Inference Parity Report

**Date:** 2026-12-18

- **Corpus Tested:** 5 representative messages (legitimate, prize scam, IP phishing, delivery scam, Unicode).
- **Tolerance:** `|p_service - p_original| < 1e-6`.
- **Result:** 100% exact class agreement, identical threshold (`0.55`), and identical model version (`2.0.0`).
