# GameScope UI Redesign — Design Audit and Plan

**Work package:** Phase A1 — Design audit  
**Branch:** `feature/ui-redesign`  
**Review status:** Proposed; awaiting owner approval before visual implementation.

## 1. Objective and scope

Refresh the React dashboard using the supplied [Kombai dashboard reference](https://agent.kombai.com/kombai-inspiration-library/app-pages/dashboards/web/18/index.html) as visual inspiration. Adapt its information hierarchy and structured layout to GameScope's own video game analytics identity, rather than copying the reference's branding, assets, content, or exact interface.

Preserve the existing data, all five navigation destinations, API contracts, game comparison, model diagnostics, predictions, assistant citations, and historical-data limitations. Do not change backend configuration, trained models, notebooks, credentials, or production deployment settings.

## 2. Current interface and before evidence

### 2.1 Desktop overview

![Existing GameScope market overview with real historical dataset](screenshots/ui-before-overview.webp)

The existing dashboard uses a blue horizontal navigation bar, cream page background, white rounded cards, blue chart series, and a shared filter panel. The screenshot shows a working local API with the unfiltered dataset:

| Baseline metric | Displayed value |
|---|---:|
| Release records | 16,719 |
| Distinct titles | 11,562 |
| Global sales | 8,920.3M |
| Platforms | 31 |
| Genres | 12 |
| Median sales | 0.17M |

Sales values are in millions of copies, not revenue.

### 2.2 Mobile navigation

![Existing deployed GameScope mobile navigation](screenshots/ui-before-mobile.webp)

The supplied mobile screenshot shows an off-canvas menu with all five destinations and a close button. Its displayed dark appearance differs from the local desktop screenshot; no cause is assumed. Mobile widths and keyboard behavior still require controlled verification.

## 3. Reference comparison

The supplied reference is a mint-green, high-contrast workspace dashboard with a left sidebar, strong typography, white content surfaces, dark outlines, and green/amber/red status accents. It is an approvals dashboard, not a gaming analytics application. The desktop reference was visually inspected; its mobile behavior has not been verified.

| Design area | Existing GameScope | Supplied reference | Proposed GameScope direction |
|---|---|---|---|
| Navigation | Horizontal desktop bar; off-canvas mobile menu | Persistent left navigation with visible active states | Dedicated desktop sidebar and compact mobile drawer; retain all five destinations |
| Layout | Centered content and four KPI cards followed by paired charts | Clearly divided workspace with panels and a separate action area | Analytics-first header, filter bar, KPI row and responsive chart grid; no purchase-order layout |
| Typography | Inter/system sans-serif; blue text, moderate heading scale | Bold sans-serif titles and compact labels; monospaced data details | Retain Inter/system fonts; use stronger headings, readable labels and tabular numbers |
| Palette | Cream, white and cobalt blue | Pale mint, white, near-black, green, amber and red | Soft sage canvas, white cards, forest-green accent and slate ink; chart colors distinguish series |
| Cards | Soft rounded cards and subtle borders/shadows | Strong dark outlines and angular surfaces | Moderate corner radius, defined borders, restrained offset shadows |
| Spacing | Generous gaps and padding; desktop navigation consumes width | Compact, consistent grouping | Reusable spacing scale with readable padding; avoid dense controls |
| Mobile | Existing drawer and responsive CSS | Not verified | Retain drawer behavior; stack panels and filters, allow local table scrolling, test at 360 and 768 px |

## 4. Proposed visual tokens

These tokens are a starting proposal, subject to owner approval and contrast testing. They are not copied from the reference source code.

| Token | Proposed value | Purpose |
|---|---|---|
| Canvas | `#E8F2EB` | Soft sage workspace |
| Sidebar | `#D7E7DC` | Distinct navigation surface |
| Surface | `#FFFFFF` | Panels, tables and input backgrounds |
| Text | `#182920` | Main text and headings |
| Muted text | `#50645A` | Secondary labels |
| Border | `#9BB2A2` | Panel and control boundaries |
| Primary | `#21613F` | Main actions and selected navigation |
| Warning | `#8A4B12` | Warning text on a light amber surface |
| Error | `#A52C35` | Error text on a pale red surface |
| Radius | 6–10 px | Shared component corners |
| Spacing | 4, 8, 12, 16, 24, 32 px | Consistent layout and control spacing |

Use restrained blue, teal, green and amber chart accents with explicit legends and labels. Color alone must not communicate status or chart meaning. Confirm final text, controls, focus indicators and chart contrast during accessibility testing.

## 5. Proposed component map

The existing `frontend/src/App.jsx` and `frontend/src/styles.css` are the primary UI files. Reuse their components and keep the data-fetching logic unchanged.

| Work unit | Existing components | Planned changes |
|---|---|---|
| A2 — Tokens | Shared CSS, chart color constants | Consolidate palette, typography, borders, spacing and interaction states |
| A3 — Application shell | `App`, navigation, top bar, `Heading` | Desktop sidebar, visible active page, consistent title area and accessible mobile drawer |
| A4 — Overview and EDA | `FilterBar`, `Overview`, `Insights`, `Metric`, `Panel`, chart helpers | Restyle filters, KPI cards, charts, legends and tooltips without changing their data |
| A5 — Library and prediction | `GameLibrary`, `RegionalTable`, `Prediction`, `Diagnostics` | Refresh tables, comparison tools, pagination, prediction form and diagnostic results |
| A6 — Assistant | `Assistant`, `AssistantReply`, `RequestState` | Restyle conversation, input, citations, loading, errors and fallback states |

## 6. Acceptance and verification plan

- Maintain all five navigation destinations on desktop and mobile.
- Compare results under identical filters before and after the redesign, including the unfiltered baseline in Section 2.1.
- Verify genre, platform, publisher and year filters, reset behavior, and invalid year ranges.
- Verify search, sort, pagination, game comparison, prediction and diagnostics.
- Verify assistant responses, citations, new-chat behavior, and fallback/error feedback.
- Inspect widths of 360, 768 and 1440 px; avoid horizontal page overflow and keep wide tables locally scrollable.
- Test keyboard navigation, visible focus, accessible contrast, loading, error and empty states.
- Run `npm run build` and any existing lint/test scripts; record actual results in the QA checklist.
- Capture updated screenshots and refresh the README after the redesign is reviewed and approved.

## 7. Review and next steps

A1 records the current interface, the reference comparison, and the proposed implementation direction. It does not implement or claim to test the redesign.

- [x] Inspect the existing JSX and CSS.
- [x] Record before screenshots.
- [x] Inspect the supplied desktop reference.
- [x] Propose visual direction and map existing components.
- [ ] Obtain repository owner approval for the plan.
- [ ] Implement A2–A6 in reviewable work units.
- [ ] Complete documentation and regression testing.

**Approval request:** Confirm the adapted sage-and-forest palette and desktop sidebar direction before visual implementation. The final design will be a distinct GameScope analytics interface inspired by the reference's visual principles.
