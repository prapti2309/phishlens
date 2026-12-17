# PhishLens — Visual Redesign 2.0 Audit (`Signal Noir 2.0`)

**Date:** 2026-12-17  
**Design System:** Signal Noir 2.0 (`#0B0D10` background, `#10141A` sidebar, `#151A21` surface, `#1B222B` elevated, `#27313B` border, `#36D6E7` accent)

---

## 1. Components Redesigned
- **Sidebar & Navigation (`.streamlit/config.toml`, `src/ui_theme.py`):**
  - Disabled Streamlit's default `app` / `1_History` sidebar navigation (`showSidebarNavigation = false`, `toolbarMode = "minimal"`).
  - Implemented custom `PhishLens` branding, `st.page_link` navigation (`Analyse`, `History`, `Model Insights`, `About`) with Material icons, and an authoritative model status indicator reading `model_version` from `models/model_metadata.json`.
- **Reusable Design Tokens & Components (`src/ui_theme.py`):**
  - `render_metric_card`, `render_section_header`, `render_empty_state`, `sn-bar-track` / `sn-bar-fill` horizontal score indicator, and `sn-badge-*` risk badges.
- **Analyse Page (`app.py`):**
  - Added `PhishLens` / `"Know before you click."` header, live character counter (`0 / 10,000 characters`), `"Analyse message"` primary cyan CTA, loading spinner, horizontal threat score bar, and structured report sections.
- **History Page (`pages/1_History.py`):**
  - Added search input, classification filter, structured table, clean detail card (with raw JSON moved into `Advanced technical details`), individual delete, and two-step clear confirmation.
- **Model Insights (`pages/2_Model_Insights.py`) & About (`pages/3_About.py`):**
  - Replaced default Streamlit metrics with `render_metric_card` and structured `sn-card` sections.

---

## 2. Bugs Investigated
1. **`"your order is delivered"` classified as `Phishing / Scam` (`prob=0.9466`, `v2.0.0`):**
   - **Root Cause:** **Training distribution**, not a bug in inference or risk scoring. Per-message feature contributions (`your` `+0.7313`, `order` `+0.5506`, `order is` `+0.3636`, `eli` `+0.2755`, `der` `+0.2735`) show that delivery-scam smishing templates dominate `"order ... delivered"` messages in the training corpus, while benign transactional delivery notifications are absent. No hardcoded keyword exceptions were added.
2. **Version Mismatch (`v1.0.0` in History vs. `v2.0.0` in Model Insights):**
   - **Root Cause:** Historical rows saved in `phishlens.db` prior to Phase 4 retain `model_version = "1.0.0"`, whereas `models/model_metadata.json` and all new predictions use `2.0.0`. Both the sidebar status and `Model Insights` read from `models/model_metadata.json`.

---

## 3. Verification
- Executed `.\.venv\Scripts\python.exe -m pytest -v`: **19/19 tests passed**.
