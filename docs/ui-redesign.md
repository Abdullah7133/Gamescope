# GameScope UI Redesign — Design Audit and Approved Plan

**Work package:** Phase A1 — Design Audit
**Branch:** `feature/ui-redesign`
**Review status:** Desktop and mobile design approved by the repository owner.
**Implementation status:** Pending — A2 to A6.

---

## 1. Objective and Scope

The objective is to redesign GameScope into a distinctive, professional gaming analytics workspace that combines a recognizable gaming identity with clear and readable data visualizations.

The final design balances visual personality with a neutral interface, ensuring that decorative elements complement rather than distract from analytical content.

The approved desktop and mobile previews are the primary visual references for implementation.

### 1.1 Functional Boundaries

The redesign must preserve:

- All five navigation destinations.
- Existing API contracts and data-fetching logic.
- Dataset integrity and historical-data limitations.
- Filtering, searching, sorting and pagination.
- Game comparison functionality.
- Sales prediction and model diagnostics.
- Assistant responses, citations and fallback behavior.

Backend configuration, trained models, notebooks, credentials and production deployment settings remain outside the UI redesign scope.

---

## 2. Current Interface and Before Evidence

### 2.1 Desktop Overview

![Existing GameScope desktop dashboard](screenshots/ui-before-overview.webp)

The existing dashboard uses a blue horizontal navigation bar, cream page background, white rounded cards, blue chart series and a shared filter panel.

The following baseline metrics were observed with the local API and unfiltered historical dataset.

| Baseline metric | Displayed value |
|---|---:|
| Release records | 16,719 |
| Distinct titles | 11,562 |
| Global sales | 8,920.3M |
| Platforms | 31 |
| Genres | 12 |
| Median sales | 0.17M |

Sales values represent millions of copies, not monetary revenue.

### 2.2 Mobile Navigation

![Existing GameScope mobile navigation](screenshots/ui-before-mobile.webp)

The previous mobile interface includes an off-canvas navigation menu with five destinations and a close button.

The supplied mobile screenshot differs visually from the local desktop interface. The reason for this difference has not been independently established.

---

## 3. Design Research and Reference Comparison

### 3.1 Initial Inspiration

The initial design research considered the following references:

- [Kombai Dashboard Reference](https://agent.kombai.com/kombai-inspiration-library/app-pages/dashboards/web/18/index.html)
- [UnitGuard-PK](https://unitguard-pk.onrender.com/)
- [Alternative GameScope Dashboard](https://gamescope.up.railway.app/)

These references informed navigation structure, information hierarchy, card organization, typography and dashboard readability.

Their proprietary assets, branding and source code must not be copied.

### 3.2 Design Evolution

Multiple visual concepts and color combinations were explored before selecting the final design.

The initial sage-green proposal was superseded by the approved neutral blue-and-white gaming theme.

The repository owner's feedback emphasized:

- A distinctive gaming personality.
- Illustrated sidebar artwork.
- Gaming controller illustrations.
- Subtle artwork within KPI cards.
- Neutral content surfaces.
- Clear and readable charts.
- Visual differentiation from other student dashboards.

### 3.3 Final Design Comparison

| Design area | Existing interface | Approved redesign |
|---|---|---|
| Navigation | Horizontal desktop navigation | Illustrated vertical sidebar |
| Background | Cream | Neutral off-white |
| Typography | Existing sans-serif hierarchy | Bold headings and compact analytical labels |
| Header | Plain page heading | Gaming controller illustration and mountain accents |
| KPI cards | Plain white cards | White cards with colored icons and subtle artwork |
| Charts | Predominantly blue | Coordinated multicolor visualization palette |
| Chart panels | Plain white containers | Blue headers and neutral plotting surfaces |
| Mobile | Existing off-canvas navigation | Approved responsive gaming-themed drawer |
| Identity | General analytics dashboard | Distinct gaming analytics workspace |

---

## 4. Final Approved Design References

### 4.1 Desktop Design

![Final approved desktop design](design-references/approved-desktop.jpeg)

The approved desktop design establishes the following visual direction:

- Persistent dark navy sidebar.
- GameScope branding and controller logo.
- Numbered navigation with recognizable icons.
- Light blue active navigation state.
- Layered blue mountain artwork and gaming flag.
- Neutral main content background.
- Gaming controller illustration in the page header.
- Compact filter controls and reset action.
- Four prominent KPI cards.
- Subtle gaming and analytics artwork inside cards.
- Blue chart panel headers.
- Multicolored data visualizations.
- Clearly presented analytical insights.

### 4.2 Mobile Design

![Final approved mobile design](design-references/approved-mobile.jpeg)

The approved mobile design preserves the desktop visual identity while adapting the layout to smaller screens.

The mobile implementation includes:

- Compact branded header.
- Hamburger navigation button.
- Collapsible sidebar drawer.
- Matching mountain artwork and gaming flag.
- Responsive controller illustration.
- Compact filter arrangement.
- Two-column KPI card grid where space permits.
- Vertically stacked chart panels.
- Readable chart legends and labels.
- Accessible navigation close control.

### 4.3 Design Lock

Both desktop and mobile previews have been approved by the repository owner.

The approved references supersede earlier design proposals.

The following elements must remain visually consistent with the approved previews:

- Color palette.
- Sidebar appearance.
- Mountain and flag artwork.
- Controller illustration.
- KPI card artwork.
- Typography hierarchy.
- Chart styling.
- Panel arrangement.
- Mobile navigation behavior.

Any material visual deviation must be discussed with the repository owner before adoption.

The previews are design targets rather than evidence of an already implemented interface.

---

## 5. Approved Visual Direction and Design Tokens

### 5.1 Interface Palette

The following implementation tokens approximate the colors in the approved previews. Exact shades will be refined against the reference images during A2.

| Token | Initial implementation value | Purpose |
|---|---|---|
| Navy | `#0B2340` | Sidebar and primary dark surfaces |
| Deep blue | `#123B63` | Sidebar gradients and branding |
| Primary blue | `#1463C7` | Buttons and interactive elements |
| Panel blue | `#19578E` | Chart panel headers |
| Light blue | `#9EDCF8` | Active navigation and accents |
| Canvas | `#F5F7FA` | Main workspace background |
| Surface | `#FFFFFF` | Cards and input surfaces |
| Text | `#10243D` | Main text and headings |
| Muted text | `#526477` | Secondary labels |
| Border | `#D2DAE5` | Card and control boundaries |

These values are implementation estimates, not independently verified exact color samples.

### 5.2 Data Visualization Palette

The visualization palette is separate from the neutral interface palette.

| Color | Initial value | Intended use |
|---|---|---|
| Blue | `#1670E8` | Primary chart series |
| Teal | `#08B3B5` | Secondary categories |
| Amber | `#FFA51F` | Additional categories |
| Purple | `#8860E8` | Additional categories |
| Sky blue | `#38A9E8` | Additional chart series |
| Pink | `#C94DB0` | Additional categories where required |

Category colors should remain consistent across related visualizations.

Charts must include readable labels, legends and units. Color must not be the only method of communicating meaning.

### 5.3 Typography and Component Styling

- Bold, readable sans-serif headings.
- Compact uppercase section labels.
- Clear hierarchy between headings, values and descriptions.
- Prominent numerical values with tabular alignment where appropriate.
- Moderate corner radii.
- Subtle borders and shadows.
- Consistent spacing and alignment.
- Visible keyboard focus states.

Typography, spacing and component dimensions will be refined against the approved previews.

### 5.4 Gaming Artwork

The approved visual identity includes:

- Layered blue mountain scenery.
- Gaming flag illustration.
- Gaming controller header artwork.
- Controller, chart and geometric card decorations.
- Small gaming-themed branding accents.

Artwork must be implemented as separate visual assets or reusable decorative components.

The dashboard must not be implemented as a static screenshot.

Decorative artwork must not obscure analytical content, interfere with interactions or introduce misleading data.

---

## 6. Component Map and Implementation Plan

The existing primary frontend files are:

- `frontend/src/App.jsx`
- `frontend/src/styles.css`

Existing React components and API integrations will be reused wherever practical.

| Work unit | Existing components | Planned changes |
|---|---|---|
| A2 — Design tokens | Shared CSS and chart color constants | Establish approved palette, typography, spacing, borders and interaction states |
| A3 — Application shell | `App`, navigation, top bar, `Heading` | Implement illustrated sidebar, branded header and responsive mobile drawer |
| A4 — Overview and EDA | `FilterBar`, `Overview`, `Insights`, `Metric`, `Panel`, chart helpers | Redesign KPI cards, filters, chart panels, legends and analytical insights |
| A5 — Library and prediction | `GameLibrary`, `RegionalTable`, `Prediction`, `Diagnostics` | Restyle tables, comparison controls, pagination, prediction forms and diagnostics |
| A6 — Assistant | `Assistant`, `AssistantReply`, `RequestState` | Restyle conversation, input, citations, loading and fallback states |

The approved overview design establishes the shared visual language for the remaining application pages.

Detailed layouts for those pages will follow the same approved visual identity without removing existing functionality.

---

## 7. Data Integrity and Functional Preservation

The approved design previews contain illustrative dashboard values and chart shapes.

The implemented dashboard must display actual values returned by the existing API.

In particular:

- Global sales must reflect the selected dataset and filters.
- Release records must not be mislabeled as distinct games.
- Chart values must not be copied from the mockups.
- Historical sales trends must retain accurate year labels and units.
- Insights must be supported by actual analytical results.
- Existing publisher and year-range filters must remain available.
- Existing median sales and other analytical metrics must remain accessible.
- Prediction outputs must come from the existing trained model.
- Assistant citations must remain connected to actual sources.

Visual matching must not compromise data accuracy or functionality.

---

## 8. Acceptance and Verification Plan

### 8.1 Visual Verification

- Compare the implemented desktop dashboard against the approved desktop preview.
- Compare the mobile layout against the approved mobile preview.
- Verify palette consistency across all five pages.
- Verify sidebar, controller and KPI artwork.
- Verify typography, spacing, alignment and panel styling.
- Record any necessary deviations from the approved references.

### 8.2 Responsive Verification

Test the application at:

- 360 px — Mobile.
- 768 px — Tablet.
- 1440 px — Desktop.

Verify that:

- Navigation remains accessible.
- Mobile drawer opens and closes correctly.
- KPI cards resize appropriately.
- Charts remain readable.
- Controls are not clipped.
- Wide tables support local horizontal scrolling.
- The page does not introduce unintended horizontal overflow.

### 8.3 Functional Regression Testing

- Verify all five navigation destinations.
- Compare identical filter results before and after the redesign.
- Verify genre, platform, publisher and year filters.
- Verify reset behavior and invalid year ranges.
- Verify game search, sorting and pagination.
- Verify game comparison.
- Verify sales prediction and model diagnostics.
- Verify assistant responses and citations.
- Verify new-chat behavior.
- Verify loading, empty, error and fallback states.

### 8.4 Accessibility and Build Verification

- Verify keyboard navigation.
- Verify visible focus indicators.
- Check text and control contrast.
- Check accessible labels.
- Run `npm run build`.
- Run existing lint and test scripts where available.
- Record actual results in the QA checklist.

### 8.5 Documentation and Handover

- Preserve original before screenshots.
- Capture actual implemented desktop and mobile screenshots.
- Update README interface previews.
- Document known limitations.
- Submit the completed branch for repository owner review.

---

## 9. Review Status and Progress

### 9.1 Phase A1 — Design Audit

- [x] Inspect existing frontend structure.
- [x] Record before screenshots.
- [x] Inspect initial design inspiration.
- [x] Compare alternative design directions.
- [x] Receive repository owner feedback.
- [x] Finalize desktop design.
- [x] Finalize mobile design.
- [x] Obtain owner approval for the final visual direction.
- [x] Preserve approved design reference images.
- [x] Update the design audit and implementation plan.

### 9.2 Remaining Implementation

- [ ] A2 — Design tokens and shared styles.
- [ ] A3 — Navigation and application shell.
- [ ] A4 — Market Overview and EDA.
- [ ] A5 — Game Library and Sales Prediction.
- [ ] A6 — Ask GameScope interface.
- [ ] Responsive and accessibility verification.
- [ ] Functional regression testing.
- [ ] README and screenshot updates.
- [ ] Final pull request and owner review.

---

## 10. Conclusion

The final approved GameScope redesign combines a neutral analytical interface with a distinctive gaming-inspired visual identity.

The approved desktop and mobile references establish the visual targets for implementation.

Phase A1 documents the design decisions and approval. It does not claim that the redesigned interface has already been implemented or tested.

The next work unit is A2 — Design Tokens and Shared Styles.
