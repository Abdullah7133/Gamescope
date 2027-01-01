# GameScope — Frontend QA Checklist

**Work package:** Phase C — Quality and handover

**Branch:** `feature/frontend-quality`

**Test date:** 1 January 2027

**Scope:** Verify the approved Phase A interface and existing functionality without changing the model, dataset or backend provider configuration.

## 1. Responsive layout (C1)

### 1.1 Test environment and method

- Local GameScope application in a desktop browser using responsive device emulation.
- Viewport targets: 360 × 800 px (mobile), 768 × 1024 px (tablet), and 1440 × 900 px (desktop).
- Navigate through each page, scroll vertically, inspect the filters and controls, and check that charts and content fit their containers.
- Game Library may scroll horizontally **inside its table container**. The surrounding page should not require horizontal scrolling.
- Open and close the navigation drawer at mobile and tablet widths; verify the desktop sidebar remains visible.

### 1.2 Acceptance criteria

- No clipped interactive controls or horizontal page overflow.
- Navigation, filters, cards and charts remain usable at all three target widths.
- Wide tables remain locally scrollable without expanding the page.
- Existing approved visual design is preserved.

### 1.3 Results

| Check | 360 px | 768 px | 1440 px |
| --- | --- | --- | --- |
| Market Overview — visible layout, filters, KPI cards and sales chart | Pass (visual) | Pass (visual) | Pass (visual) |
| EDA Insights | Pass (manual report) | Pending | Pending |
| Game Library and table scrolling | Pass (manual report) | Pending | Pending |
| Sales Prediction | Pass (manual report) | Pending | Pending |
| Ask GameScope | Pass (manual report) | Pending | Pending |
| Navigation and responsive sidebar | Pass (manual report) | Pass (visual) | Pass (visual, sidebar displayed) |
| Full-page overflow and off-screen content | Pass (manual report) | Pending | Pending |

**Status key:** Pass (visual) = checked in the supplied screenshot; Pass (manual report) = tester reported the requested checks were satisfactory; Pending = not yet explicitly confirmed. Screenshot checks cover the visible area only.

### 1.4 Evidence and observations

- 360 px: Market Overview screenshot shows a compact header, stacked filters, two-column KPI cards and a resized sales chart. The tester subsequently reported all requested mobile checks were satisfactory.
- 768 px: Market Overview and open navigation drawer screenshots show a single-column chart layout, two-column KPI cards, visible controls and the drawer overlay.
- 1440 px: Market Overview screenshot shows the desktop sidebar, in-line filters, four KPI cards and side-by-side charts.
- The current frontend source was compared with the approved Phase A files; no content differences were found after normalizing Windows line endings.
- No responsive defect was reported in the verified scope. No source-code changes were made solely to create a commit.

**Remaining verification:** Confirm the other pages, full-page overflow and table scrolling at tablet and desktop widths. Complete any outstanding checks during regression testing.

## 2. Accessibility and interface feedback (C2)

Pending: keyboard navigation, labels, focus visibility, colour contrast, loading, empty and error states, including retry behavior.

## 3. Regression testing (C3)

Pending: all pages and existing interactions, filters, game search and comparison, predictions, diagnostics, assistant responses and citations, mobile navigation, production build, and available test or lint scripts.

## 4. Unresolved issues and limitations

- The local assistant's evidence-only fallback was observed previously when AI generation was unavailable. Provider configuration is outside the scope of this responsive-layout checkpoint and will be verified and documented separately during regression testing.
- Responsive evidence uses browser emulation rather than a physical-device test.
- No claim of full accessibility compliance or complete regression coverage is made at this stage.
