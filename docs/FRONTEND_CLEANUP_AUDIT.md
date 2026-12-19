# PhishLens — Complete Repository-Wide Figma & UI Discovery Audit

**Date:** 2026-12-19  
**Branch:** `staging`  
**Scope:** Entire repository (excluding `node_modules/`, `.venv/`, `.git/`).

---

## Category A — Definitely Obsolete Figma-Related & Ad-Hoc Screenshot Files
| Exact Relative Path | File Type | Purpose | Referenced? | Safe to Delete? |
| :--- | :--- | :--- | :--- | :--- |
| `Screenshot 2026-12-18 161749.jpg` | `.jpg` | Ad-hoc UI screenshot | No | **Yes** |
| `FIGMA_IMPLEMENTATION_PLAN.md` | `.md` | Old Figma-to-code plan | No | **Yes** (if no longer needed as history) |
| `FIGMA_IMPLEMENTATION_REPORT.md` | `.md` | Old Figma-to-code report | No | **Yes** (if no longer needed as history) |

*(Note: No `.fig`, `.figma`, exported `.svg`, or Figma plugin asset folders exist in the repository.)*

## Category B — Old UI Implementation Files (`apps/web/src/`)
| Exact Relative Path | File Type | Purpose | Referenced By | Safe to Delete? |
| :--- | :--- | :--- | :--- | :--- |
| `apps/web/src/styles/theme.css` | `.css` | Signal Noir CSS tokens & layout | `App.tsx` | **Only during UI rebuild** |
| `apps/web/src/components/Sidebar.tsx` | `.tsx` | Sidebar navigation component | `App.tsx`, `DashboardPage.tsx` | **Only during UI rebuild** |
| `apps/web/src/components/ui.tsx` | `.tsx` | `PageHeader`, `MetricCard`, `RiskBadge`, `EmptyState` | `AnalysePage`, `HistoryPage`, `DashboardPage`, `EmailAnalyzerPage` | **Only during UI rebuild** |

## Category C — Mixed Files Containing UI & Working Application Logic (`apps/web/src/`)
- `apps/web/src/App.tsx`
- `apps/web/src/pages/DashboardPage.tsx`, `AnalysePage.tsx`, `HistoryPage.tsx`, `EmailAnalyzerPage.tsx`, `QRScannerPage.tsx`, `ThreatAnalyticsPage.tsx`, `ModelInsightsPage.tsx`, `LoginPage.tsx`, `SignupPage.tsx`, `AccountPage.tsx`, `SettingsPage.tsx`, `AboutPage.tsx`

## Category D — Essential / Unrelated Files (Must Preserve)
- `apps/web/src/lib/api.ts`, `authClient.ts`, `theme.tsx`, `main.tsx`, `vite-env.d.ts`, `index.html`, `package.json`, `tsconfig.json`, `vite.config.ts`
- `apps/api/`, `services/inference/`, `src/`, `pages/`, `models/`, `migrations/`, `tests/`, `extension/`, `reports/confusion_matrix.png` (ML evaluation artifact).
