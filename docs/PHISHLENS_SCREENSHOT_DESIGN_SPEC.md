# PhishLens — Complete Screenshot Design Specification (All 8 Reference Images)

**Date:** 2026-12-19  
**Sources Inspected (8 files, 12 screens):**
1. `login nd registration.jpg` → `01 · Login`, `02 · Registration`
2. `forget pw nd email verification.jpg` → `03 · Forgot Password`, `04 · Email Verification`
3. `dashboard.jpg` → `05 · Main Dashboard`
4. `analusis.jpg` → `06 · Analysis Centre`, `07 · Analysis Results`
5. `Screenshot 2026-12-19 155807.jpg` → `08 · Analysis History`
6. `Screenshot 2026-12-19 155842.jpg` → `09 · Analytics`, `10 · Reports`
7. `Screenshot 2026-12-19 155903.jpg` → `11 · Account Settings`
8. `Screenshot 2026-12-19 155923.jpg` → `12 · Help & Support`

---

## 1. Visual System & Tokens
- **Background:** `#090A0F` (Dark) / `#F6F8FA` (Light)
- **Sidebar & Cards:** `#12141C` (`1px solid #1E2230`, `border-radius: 10px`)
- **Inputs & Nested Wells:** `#0D0F15` (`1px solid #1E2230`, `border-radius: 8px`)
- **Primary Accent:** `#5B52F0` (hover `#4F46E5`, white `#FFFFFF` text)
- **Typography:** `Inter`, `24px` bold page headings, `14px` card titles, `13px` body, `12px` muted (`#8E95A5`) metadata
- **Semantic Badges:** Safe `#22C55E` (`rgba(34,197,94,0.14)`), Suspicious/Caution `#F59E0B` (`rgba(245,158,11,0.14)`), Malicious/High Risk `#EF4444` (`rgba(239,68,68,0.14)`)

## 2. Shared Shell & Navigation
- **Sidebar (`240px`):** Top `PhishLens` indigo shield badge + wordmark; 7 primary links (`Overview`, `Analyse`, `Analysis History`, `Reports`, `Analytics`, `Settings`, `Help & Support`); bottom user profile (`EV` avatar, name, email) + `Account` / `Logout`.
- **Top Breadcrumb Bar:** `PhishLens / <Section>` on left; search/theme/notification/avatar controls on right.

## 3. Screen-by-Screen Inventory
- **`01 · Login` & `02 · Registration`:** 50/50 split screen; left form + footer, right value proposition (`See the threat before you trust it.` / `Private by architecture.`).
- **`03 · Forgot Password` & `04 · Email Verification`:** Centered `420px` `#12141C` card with top `PhishLens` logo and bottom footer.
- **`05 · Main Dashboard`:** Greeting + `Analyse Something` CTA, 4-column KPI row, `Recent analyses` table + `Threat distribution` bar + `Quick analysis` shortcuts.
- **`06 · Analysis Centre`:** Demo Mode banner, 3-tab switcher (`Text Analysis`, `Email (.eml)`, `QR Code`), textarea with character counter + `Clear` / `Analyse Message`.
- **`07 · Analysis Results`:** Red-bordered Threat Score (`88 / 100`) banner, `Detection signals` weights + `Extracted URL`, `Recommended user action`, and `Model & scoring metadata` donut.
- **`08 · Analysis History`:** Search + verdict/method/sort filter bar, 6-column table (`Date`, `Input summary`, `Method`, `Score`, `Verdict`, `Actions`: `Open` / `Delete`).
- **`09 · Analytics` & `10 · Reports`:** `Total analyses over time` bar chart, `Verdict distribution` donut, `Analysis method breakdown`, `High-risk activity`; `Security Reports` table (`Download` / `Delete`).
- **`11 · Account Settings`:** `Profile Information`, `Password management`, `Active session` (`Log out`), and red-tinted `Delete account` card.
- **`12 · Help & Support`:** 3-column risk band cards (`0–29`, `30–59`, `60–100`), `Frequently asked questions` accordion, and `Contact support` form.

## 4. Responsive Behaviour
- Desktop (`1440px`): `240px` sidebar + 4-col/2-col grids.
- Tablet (`<= 900px`): 2-col KPIs, single-column auth.
- Mobile (`<= 768px`): Top-wrapped navigation, 1-col stacked cards, full-width inputs/buttons.
