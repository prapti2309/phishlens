# PhishLens — Browser Extension Architecture (Manifest V3)

**Date:** 2026-12-18

- **Prototype Files:** `extension/manifest.json`, `extension/popup.html`, `extension/popup.js`.
- **Privacy-First Design:** Uses `activeTab` permission only (no `history`, no `<all_urls>` background listeners). Scans only on explicit user click, skips `chrome://` / `about:` / non-HTTP(S) pages, and never transmits page contents.
- **Backend Integration Note:** Streamlit does not expose a stateless REST endpoint; production extension integration requires a dedicated FastAPI/Starlette microservice wrapping `PhishLensPredictor` + `inspect_urls()` with Supabase JWT verification.
