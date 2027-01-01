# GameScope — Frontend QA Checklist

**Work package:** Phase C — Quality and handover

**Branch:** `feature/frontend-quality`

**Verification date:** 1 January 2027

**Scope:** Responsive layout, accessibility, feedback, regression testing and verification of the approved GameScope functionality. The historical dataset, trained model, API contracts and backend provider configuration were not changed as part of this work package.

**Handover status:** Ready for owner review, with the known limitations in Section 6.

## 1. Test environment and evidence

- Windows laptop, local frontend in Chrome, and local FastAPI backend.
- Frontend development URL: `http://127.0.0.1:5173`; backend: `http://127.0.0.1:8000`.
- Responsive testing used Chrome DevTools emulation at 360 × 800, 768 × 1024 and 1440 × 900 px.
- Browser interactions were manually tested by the project contributor. Screenshots and terminal results were reviewed for the checks identified below.
- The production build and existing Python test suite were executed on the contributor's laptop.

| Result | Meaning |
| --- | --- |
| Pass — evidence | A supplied screenshot or terminal result supports the recorded observation. |
| Pass — manual | The contributor confirmed the requested manual checks; a separate screenshot is not available for every action. |
| Limited | The expected fallback works, but the full capability could not be verified. |
| Not tested | No result is claimed for this environment or test method. |

## 2. C1 — Responsive layout

### 2.1 Acceptance criteria

- No clipped controls or unintended horizontal page scrolling at the three target widths.
- Filters, navigation, cards, charts, prediction form and assistant remain usable.
- Wide release tables can scroll horizontally within their own container, without expanding the surrounding page.
- The approved desktop and mobile visual direction remains intact.

### 2.2 Results

| Check | 360 px | 768 px | 1440 px |
| --- | --- | --- | --- |
| Market Overview — visible layout and chart sizing | Pass — evidence | Pass — evidence | Pass — evidence |
| EDA Insights | Pass — manual | Pass — manual | Pass — manual |
| Game Library and table scrolling | Pass — manual | Pass — manual | Pass — manual |
| Sales Prediction | Pass — manual | Pass — manual | Pass — manual |
| Ask GameScope | Pass — manual | Pass — manual | Pass — manual |
| Sidebar and navigation | Pass — manual | Pass — evidence | Pass — evidence (desktop sidebar) |
| Whole-page overflow and off-screen content | Pass — manual | Pass — manual | Pass — manual |

### 2.3 Findings and follow-up

The initial C1 source audit found no content differences from the approved Phase A frontend when Windows line endings were normalized. The initial responsive verification was committed as documentation rather than making unnecessary cosmetic changes. During additional testing, the market filter popup was observed extending beyond the emulated viewport, and its focus outline did not align with the complete filter control. Section 3 records the subsequent improvements.

The standard chart tooltip is activated by mouse movement on desktop and by tapping a point in the touch-emulation workflow. Exact physical-device drag behavior was not independently verified. No change to the chart data or calculation was made.

## 3. C2 — Accessibility and interface feedback

### 3.1 Implemented changes

| Area | Improvement |
| --- | --- |
| Keyboard access | Skip-to-content link, visible focus, page-heading focus after navigation, and named focusable table scroll regions. |
| Mobile navigation | Focus remains in the open menu; underlying main content is made inert. Closing the menu restores focus appropriately. |
| Accessible feedback | Status announcements for comparison selection, loading, empty results and API errors; invalid year inputs reference the validation message. |
| Market filters | Clear loading/error feedback and retry action; unavailable API-driven options cannot be selected while loading or after failure. |
| Prediction | Inputs and submit/reset controls are protected during a pending estimate. A failed request clears the old estimate and exposes an explicit retry. |
| Assistant | Failed question can be retried with its original payload without appending another user message. New responses and feedback are brought into view. |
| API health | Initial connection and periodic health checks report actual endpoint availability. Checks are scheduled 10 seconds after the previous check completes, with a 5-second request timeout; a manual retry remains available. |
| Contrast | White text on the changed blue button gradient has improved contrast. The former light endpoint (#0876e6) was approximately 4.43:1 against white; the updated endpoint (#0867c9) is approximately 5.54:1. This is a targeted calculation, not a complete contrast audit. |
| Motion | Reduced-motion preference limits transition effects and disables the spinner animation. |

### 3.2 Additional issues identified during regression

| Issue | Resolution | Result |
| --- | --- | --- |
| Header Search games shortcut opened Game Library but did not focus the search input. | Move focus to the actual search field, including when the library is already open. | Pass — manual |
| Focus outline appeared around the inner select instead of the full filter. | Apply the visible focus ring to the containing filter without removing keyboard focus. | Pass — evidence (outer ring) |
| Native option popup extended outside the emulated viewport. | Use progressively enhanced customizable select styling where supported, constrain popup size, and retain native select fallback elsewhere. | Pass — manual (contributor accepted the revised appearance) |

### 3.3 Accessibility and failure-recovery checks

| Check | Result | Observation |
| --- | --- | --- |
| Tab and Shift+Tab, Enter and Space, visible focus and skip link | Pass — manual | Contributor confirmed the requested keyboard tests. |
| Mobile menu Escape, opening and closing | Pass — manual | Drawer behavior verified in the manual workflow. |
| Backend stopped and page reloaded | Pass — evidence | API unavailable, retry connection, retry filter options, and page-level Retry displayed. |
| Backend restarted and retry buttons used without reloading the page | Pass — evidence | API online and full dashboard values restored. |
| Failed prediction with form values already entered | Pass — evidence | Estimate unavailable, preserved inputs and Retry estimate shown; stale result removed. |
| Prediction retry after backend restart | Pass — manual | Contributor confirmed the same estimate returned. |
| Failed assistant question | Pass — evidence | Error and Retry question displayed, original question preserved. |
| Assistant retry after backend restart | Pass — evidence | Dataset-based response returned for Action games. No duplicate user question is visible in the supplied view. |
| Stale API status after stopping backend without refreshing | Pass — manual (after fix) | Initially reproduced in prediction and assistant screenshots. The periodic health check was added and contributor confirmed stop/restart verification. |
| Separate automated accessibility scan or screen-reader audit | Not tested | Manual keyboard and source review are not a certification of accessibility compliance. |

## 4. C3 — Functional regression testing

### 4.1 Market Overview and EDA Insights

| Test | Result | Expected/observed outcome |
| --- | --- | --- |
| Unfiltered overview | Pass — evidence | 16,719 records, 8,920.3M global sales, 31 platforms and 12 genres. |
| Action genre filter | Pass — manual | 3,370 records and 1,745.27M sales; the assistant analytics response independently displays the same totals. |
| Platform, publisher and year filters | Pass — manual | Dashboard responds to active filters. |
| Reversed custom year range | Pass — manual | Starting year 2015 and ending year 2010 produce validation feedback. |
| Reset Filters | Pass — manual | Default unfiltered scope restored. |
| Sales distribution and review-score charts | Pass — manual | EDA outputs display and respond to filters. |
| Diagnostics and feature importance | Pass — manual | Model diagnostics display; fixed held-out diagnostics do not change with market filters. |
| Chart interaction | Pass — evidence / manual | Desktop tooltip displays year and sales; tap behavior was discussed and accepted in emulation. |

### 4.2 Game Library

| Test | Result |
| --- | --- |
| Search for Mario and clear search | Pass — manual |
| Sort global sales ascending and descending | Pass — manual |
| Change page size to 10, 20 and 50 | Pass — manual |
| Next and previous page | Pass — manual |
| Select two releases and inspect their comparison | Pass — manual |
| Remove individual comparison and clear selection | Pass — manual |
| Search for xyznotfound123 and show empty state | Pass — manual |
| Table scrolling at mobile width | Pass — manual |
| Header search shortcut and automatic input focus | Pass — manual |

### 4.3 Sales Prediction

| Test | Result | Observation |
| --- | --- | --- |
| Required-field validation | Pass — manual | Empty form is rejected. |
| Known input: PS4 / Action / Ubisoft / 2015 | Pass — evidence | 0.411M estimated global copies (approximately 411,175 copies). |
| Invalid year: 1900 | Pass — manual | Year validation prevents submission. |
| Unseen publisher: Test Studio | Pass — manual | Estimate with appropriate warning. |
| Edit attributes after estimate | Pass — manual | Old result clears. |
| Reset prediction | Pass — manual | Inputs reset and default year returns to 2015. |
| Held-out metrics and model caveats | Pass — evidence | MAE 0.4492M, median baseline MAE 0.4630M, RMSE 1.0635M, R² 0.1696. |

### 4.4 Ask GameScope

| Test | Result | Observation |
| --- | --- | --- |
| Show historical sales trends for Action games. | Pass — evidence | Dataset-calculated answer: 3,370 release records, 1,745.27M global sales, 0.19M median. |
| Explain how the Random Forest predicts sales. | Limited — evidence | Evidence-only fallback with model and dataset references. |
| What factors influence game sales? | Limited — evidence | Evidence-only fallback with cleaning and dataset references. |
| What is the capital of France? | Pass — evidence | Correctly labeled out of scope with guidance to ask about GameScope topics. |
| Source references display and expand | Pass — evidence | Source titles, excerpts and Open source links visible. |
| Open source links, New conversation and mobile messages | Pass — manual | Contributor confirmed remaining checks. |
| Live provider-generated answers | Limited | Generation unavailable in the local environment; full live RAG generation has not been verified. |

## 5. Technical verification

### 5.1 Frontend production build

Command from `frontend/`:

```cmd
npm run build
```

| Metric | Final result |
| --- | --- |
| Vite version | 6.4.6 |
| Modules transformed | 1,994 |
| Build time | 6.95 seconds |
| JavaScript bundle | 649.73 kB (182.24 kB gzip) |
| CSS bundle | 57.79 kB (12.41 kB gzip) |
| Errors | None |
| Result | **PASS** |

Vite emitted its non-blocking warning for chunks larger than 500 kB after minification. The warning also existed before Phase C. The `npm run` output listed only `dev`, `build` and `preview`; no separate frontend lint or test script was defined.

### 5.2 Existing backend test suite

Command from the repository root with the Python virtual environment activated:

```cmd
python -m unittest discover -s backend/tests -v
```

| Metric | Result |
| --- | --- |
| Tests executed | 25 |
| Failed tests | 0 |
| Time | 5.993 seconds |
| Final output | **OK** |

The suite covered API behavior, filters, diagnostics, search/sorting/pagination, prediction consistency, health/readiness, RAG fallback and generation contracts, Gemini failure handling, RAG pipeline protocol, and artifact startup checks. Expected RAG fallback logs appeared during the negative-case tests and did not constitute test failures. Passing these tests does not establish successful live provider generation.

### 5.3 Evidence record

The following contributor-supplied screenshots were reviewed during Phase C. Filenames identify the evidence in the testing conversation; they are not claimed to be additional files committed in the repository.

| Evidence | Observation |
| --- | --- |
| image(20270101-153036).webp | 360 px Market Overview |
| image(20270101-153245).webp and image(20270101-153258).webp | 768 px overview and navigation drawer |
| image(20270101-153458).webp | 1440 px overview |
| image(20270101-155232).webp and image(20270101-155344).webp | Connection failure and recovery |
| image(20270101-155623).webp and image(20270101-155853).webp | Successful prediction and failure/retry state |
| image(20270101-160210).webp and image(20270101-160254).webp | Assistant failure and successful analytics retry |
| image(20270101-161930).webp and image(20270101-162052).webp | Filter focus ring and native popup overflow observation before popup enhancement |
| image(20270101-172205).webp, image(20270101-172250).webp, image(20270101-172312).webp and image(20270101-172434).webp | Assistant fallback, out-of-scope behavior and expanded sources |
| image(20270101-172650).webp | Available frontend scripts |
| image(20270101-172844).webp | All 25 automated backend tests passed |
| image(20270101-173002).webp | Final production build passed |

## 6. Unresolved issues and limitations

| Item | Status and follow-up |
| --- | --- |
| Local AI generation | Open. Evidence-only fallback is working, but generated responses are unavailable. Similar fallback was observed before Phase C. Verify the configured provider, model availability, server-side credentials and logs in a separate backend task; never commit secrets. The precise current cause has not been established. |
| Retrieval evidence quality | Open for future review. One expanded fallback source contained only a document heading, and separately numbered excerpts can share a document title. Review retrieval/chunk quality independently of the frontend reference display. |
| Bundle size | Non-blocking. The final JavaScript bundle exceeds Vite's 500 kB warning threshold. Evaluate route/component splitting and dependency impact in a separate performance task. |
| LangChain maintenance | Non-blocking. The backend tests emitted a `langchain-community` deprecation warning. Review the recommended migration and FAISS integration in a future backend maintenance task. |
| Browser/device coverage | Limited. Responsive verification used Chrome DevTools emulation. Physical-device testing, additional browsers, and the native dropdown fallback on unsupported browsers remain unverified. |
| Accessibility coverage | Limited. Manual keyboard interaction and selected contrast changes were checked; a complete screen-reader, automated accessibility and WCAG audit was not performed. |

## 7. Handover and acceptance

- C1: Documented responsive verification; subsequent reproducible filter popup and focus issues addressed during Phase C.
- C2: Implemented and manually verified accessibility and explicit request feedback, including health recovery.
- C3: Verified existing UI interactions; the production build and all 25 existing backend tests passed.
- No change to the training data, model artifacts, or backend provider configuration is included in the Phase C frontend changes.
- Full live RAG generation remains unresolved and is not represented as passing.
- Submit the separate Phase C pull request from `feature/frontend-quality` into `main` for Abdullah's final review. Do not claim owner approval until the review is complete.
