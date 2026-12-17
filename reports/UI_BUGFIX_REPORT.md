# PhishLens — Critical UI Bug Fix & Redesign Completion Report

**Date:** 2026-12-17

---

## 1. Clear Input Bug (`StreamlitWidgetAlreadyInstantiatedError`)
- **Root Cause:** `app.py` assigned `st.session_state["message_input"] = ""` inside the `if st.button("Clear input"):` block *after* `st.text_area(..., key="message_input")` had already been instantiated.
- **Fix Implemented:** Replaced the inline assignment with an `on_click=_clear_message_input` callback on `st.button("Clear input", ...)`. Streamlit executes `on_click` callbacks before the rerun instantiates widgets, preventing `StreamlitWidgetAlreadyInstantiatedError` while preserving the character counter, 10,000-char limit, and SQLite history.

## 2. Model Insights Data Source & Version Consistency
- **Authoritative Source:** `models/model_metadata.json` (`model_version: "2.0.0"`, `dataset_version: "2.0.0-expanded"`, `total_samples: 73078`, `selected_threshold: 0.55`).
- **Distinction Added:** Added an explicit note in `pages/2_Model_Insights.py` clarifying that these are fixed held-out test set benchmark metrics rather than live per-request statistics, plus an explicit unavailable-state guard if `test_metrics` or `model_version` is missing.
- **Version Consistency:** Sidebar status (`src/ui_theme.py`), `PhishLensPredictor` (`src/predict.py`), and `Model Insights` (`pages/2_Model_Insights.py`) all read from `models/model_metadata.json`.

## 3. Tests Executed
- `.\.venv\Scripts\python.exe -m pytest -v`: **19 passed** (`0` failed, `0` skipped).
