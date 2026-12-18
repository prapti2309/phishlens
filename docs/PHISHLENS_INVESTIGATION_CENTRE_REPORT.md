# PhishLens — Investigation Centre Report

**Date:** 2026-12-18

- **Implemented:** Redesigned `apps/web/src/pages/HistoryPage.tsx` into the **Investigation Centre** using `PageHeader`, `MetricCard`, `RiskBadge`, and `EmptyState`.
- **Features:** Search by `inputPreview`, classification/risk/sort filters, 10-per-page pagination, Investigation Detail panel, PDF report generation (`POST /api/v1/reports/generate`), and two-step delete confirmation (`DELETE /api/v1/history/:id`).
- **Verification:** `npm run build:web`, `npm run typecheck:api`, `npm --prefix apps/api test`, and `.\.venv\Scripts\python.exe -m pytest -q` all pass.
