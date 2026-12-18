# PhishLens — Theme & Accessibility Report

**Date:** 2026-12-18

- **Root Cause Fixed:** Streamlit's internal markdown/headings, `stSelectbox`, `stExpander`, `::placeholder`, and `pages/2_Model_Insights.py` Plotly Confusion Matrix previously inherited dark-theme colors in Light Mode.
- **Fix Implemented:** Centralised CSS variables (`--bg`, `--sidebar`, `--surface`, `--elevated`, `--border`, `--accent`, `--accent-fg`, `--text`, `--muted`, `--danger`, `--danger-bg`, `--warning`, `--warning-bg`, `--success`, `--success-bg`) in `src/ui_theme.py`, explicit `.stApp` text/placeholder rules, and dynamic Light/Dark Plotly chart colors in `pages/2_Model_Insights.py`.
- **Verified:** `test_theme_mode_persistence` passes for `Dark`, `Light`, and `System`.
