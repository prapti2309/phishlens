# PhishLens — Phase 6: Product Experience & Explainability Refinement Audit

**Date:** 2026-12-17  
**Production Model:** `v2.0.0` (`73,078`-sample expanded dataset, `threshold=0.55`)

---

## 1. Design & UX Improvements
- **Signal Noir Consistency:** Maintained `#0B0D10` background, `#13171D` / `#191F27` surfaces, `#252D37` borders, `#36D6E7` accent, and `#FF5C64` / `#F4B942` / `#45C99A` risk indicators.
- **Accessibility:** Added `:focus-visible` `2px solid #36D6E7` outline for keyboard navigation across buttons, textareas, inputs, and select controls (`src/ui_theme.py`).
- **Responsiveness:** Added `@media (max-width: 768px)` padding adjustments for `.pl-card` and `.pl-metric-card` to prevent cramped layouts on narrow viewports.
- **History Experience:** Added real-time message text search alongside classification filtering, individual record deletion, and two-step confirmation for clearing history (`pages/1_History.py`).
- **Model Insights:** Updated to display both `model_version` (`2.0.0`) and `dataset_version` (`2.0.0-expanded`) from `models/model_metadata.json` (`pages/2_Model_Insights.py`).

## 2. Functionality & Explainability Verified
- **Analyse Page (`app.py`):** Prioritises Verdict + Threat Score, Risk Breakdown (70% Text / 30% URL / Combined), Suspicious Evidence (explicitly labelled as heuristic rules), URL Inspection, Why This Result (expandable learned ML feature contributions), and Recommended Action.
- **Model Integrity:** `PhishLensPredictor` loads `v2.0.0` once at startup; no fake data or LLM APIs are used.

## 3. Remaining Limitations
- Streamlit's built-in sidebar and `st.dataframe` have framework-level layout constraints on very narrow mobile screens (< 360px).
- Transactional benign notifications (e.g., delivery/bank alerts) remain a known false-positive edge case until benign transactional samples are added to the training corpus.
