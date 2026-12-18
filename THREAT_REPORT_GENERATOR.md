# PhishLens — Stage 2: PDF Threat Report Generator

**Date:** 2026-12-18

- **Implemented:** `src/report_generator.py` (`generate_threat_pdf`) integrated into `app.py` via `st.download_button`.
- **Capabilities:** Generates structured PDF investigation reports with PhishLens branding, report ID, timestamp, verdict, threat score, ML score, threshold, URL findings, recommended actions, and model/dataset versions, with Unicode/Latin-1 sanitization.
- **Tests:** `tests/test_qr_and_pdf.py` (`test_generate_threat_pdf_with_unicode_and_urls`) verifies valid `%PDF` output.
