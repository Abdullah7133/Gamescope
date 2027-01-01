# GameScope — Illustrated User Guide

## 1. Introduction

GameScope is a university data science project for exploring historical video game sales, inspecting market patterns and review coverage, comparing game/platform releases, estimating sales from a trained Random Forest model and asking source-grounded questions.

This guide explains how to use the five workspaces in the redesigned interface. Screenshots are from the Phase A local application using the historical dataset, not newly captured images of the production site. Displayed values may change with filters, dataset versions and model artifacts.

**Open GameScope:** [Hosted dashboard](https://gamescope-seven.vercel.app/).

For local installation, follow the [Windows setup](application_setup.md). For hosting or service problems, consult the [deployment and troubleshooting guide](deployment.md).

### 1.1 Understand the data before use

- A release record represents a game on a particular platform, not necessarily a unique game.
- Sales are in millions of copies (M), unless individual copies are explicitly displayed.
- The dataset is a historical snapshot from the 2016-era data source, not a live market feed.
- Release-year trends group observed sales by the year games were released; they do not measure transactions in that calendar year.
- Predictions are approximate historical-model estimates and are not guaranteed commercial forecasts.
- Missing reviews are unavailable information, not a score of zero.

## 2. Navigation and market filters

### 2.1 Desktop workspace

![Redesigned desktop Market Overview](screenshots/after-ui-Market%20Overview.png)

*Figure 1. Market Overview showing the desktop navigation, shared filters, KPI cards, release-year chart and regional breakdown.*

The sidebar provides five pages:

| Workspace | Main task |
|---|---|
| Market Overview | Explore sales volume, releases and market shares |
| EDA Insights | Interpret distributions, ratings and model diagnostics |
| Game Library | Search and compare release records |
| Sales Prediction | Generate a historical sales estimate |
| Ask GameScope | Ask questions using dataset calculations or retrieved evidence |

Select a page using the sidebar. The top-bar **Search games** shortcut opens the Game Library. The API indicator reports reachability of the health endpoint; it does not establish that the dataset, prediction or RAG provider is fully operational.

### 2.2 Apply filters

The shared market filters appear on Market Overview, EDA Insights, Game Library and Ask GameScope. Sales Prediction uses its own input form.

1. Open Market Overview (Figure 1).
2. Choose a **Platform** from the dropdown (for example PS4).
3. Choose a **Genre** (for example Action).
4. Choose a **Year**, or select **Custom range** for inclusive From/To year bounds.
5. To narrow results by publisher, expand **Publisher filter** and choose a label.
6. Observe how the displayed records, KPI figures and charts update.
7. Select **Reset Filters** to return all shared market categories and year fields to their unrestricted state.

A filter value of All means no restriction on that field. Different active filters are combined; a restrictive combination may return no matching releases. Use a broader selection if needed. If the starting year is later than the ending year, correct the range before continuing.

Shared filters persist when navigating among market pages. They affect the filtered EDA statistics and supported numerical assistant calculations. They do **not** redefine the model's fixed chronological test set or automatically fill the independent prediction form.

## 3. Market Overview

### 3.1 Read the KPI cards

Refer to Figure 1. With the full historical dataset and unrestricted filters, the local screenshot shows:

| KPI | Recorded value | Meaning |
|---|---:|---|
| Release records | 16,719 | Game/platform observations |
| Distinct titles | 11,562 | Non-null unique game names |
| Global sales | 8,920.3M | Sum of reported global copies |
| Platforms | 31 | Distinct recorded platforms |
| Genres | 12 | Distinct recorded genres |
| Median sales | 0.17M | Typical release sales using the median |

A total can increase simply because a category contains more records. Use release counts and median sales alongside totals when comparing platforms, genres and publishers.

### 3.2 Explore the charts

1. Inspect **Global Sales Over Time**. Hover over points to see reported sales by release year. The year series excludes missing and out-of-snapshot years.
2. Review **Regional Breakdown**. Regional shares use the sum of recorded regional sales as their denominator. The regional sum may differ slightly from the reported global total.
3. Review **Sales by Genre** to identify the leading categories. Expand **View all genres** when available.
4. Scroll down for top platforms, release volumes, leading publishers, regional genre preferences and sales tables.
5. Read the interpretation and key insights alongside the charts.

**Example task:** Compare the overall market with the Action genre. Select Action and note the changes; reset filters to compare with the broader market. The unfiltered historical dataset records approximately 1,745.27M global copies for Action. This does not imply it has the highest typical sales per release.

## 4. EDA Insights and diagnostics

![EDA Insights sales distribution and review analysis](screenshots/after-ui-EDA%20Insights.png)

*Figure 2. EDA Insights showing the global sales distribution, mean and median comparison, and review-score bands.*

### 4.1 Explore historical distributions

1. Select **EDA Insights** in the sidebar.
2. Choose a market subset using the shared filters, or reset them for all records.
3. Read **Sales distribution** to identify how releases are distributed across global sales ranges.
4. Compare the mean and median under **How typical is the average?**. In the full data, mean sales are approximately 0.53M and median sales are 0.17M.
5. Observe the IQR-based outlier threshold and count. The full-dataset display reports 1,892 high outliers above 1.085M. These observations remain in the analysis.
6. Compare Critics and Players review-score panels. Each shows the rated-record count, median sales by score band and Pearson correlation when enough valid observations exist.

Unequal rating coverage and extreme sales values limit interpretation. A stronger score/sales correlation does not prove that high ratings cause sales.

### 4.2 Interpret model diagnostics

Scroll below the exploratory charts to **Model diagnostics**.

| Panel | How to interpret |
|---|---|
| Actual vs. predicted sales | Horizontal = actual, vertical = estimated, both in millions. The diagonal represents perfect agreement. Points below it are underestimates. |
| Prediction errors | Actual minus predicted sales. Negative residuals indicate overestimation. |
| Which inputs did the forest use? | Grouped impurity-based feature importance. This can favor high-cardinality inputs and is not causal evidence. |
| Average absolute error | Compare the forest MAE with the median baseline; lower is better. |

Diagnostics use the fixed 2014–2015 test releases and are not recalculated for each market filter. The saved notebook results show MAE of 0.4492M for the forest versus 0.4630M for the median baseline, indicating a modest improvement. See [Data and Model Evaluation](data-and-model.md) for the full methodology.

## 5. Game Library

![Game Library showing search, rows per page and release comparison checkboxes](screenshots/after-ui-Game%20Library.png)

*Figure 3. Library table with search field, sortable columns, pagination settings and comparison selection.*

### 5.1 Search and sort

1. Select **Game Library**, or use the top-bar **Search games** shortcut.
2. Set market filters as desired; select Reset Filters for an unrestricted search.
3. Type a game name or publisher in the search field, for example Nintendo or Wii Sports.
4. Select **Search** or submit with Enter. Matching is a case-insensitive substring of title or publisher.
5. Select a column heading to sort. Select the same heading again to reverse ascending/descending order. The active arrow marks sorting direction.
6. Choose **Rows per page** (10, 20, 50 or 100), and use the previous/next controls below the table.
7. Clear the search using its clear control when a search is active.

The Global column displays global sales; NA, EU, JP and Other are regional sales in millions. A dash indicates missing information, not zero.

### 5.2 Compare two releases

1. With unrestricted filters, sort by Global sales descending (the initial default).
2. Tick the checkbox for Wii Sports (Wii).
3. Tick the checkbox for Mario Kart Wii (Wii).
4. Check the toolbar shows **2/2 selected**.
5. Scroll below the table to **Release comparison**. Compare global sales and the separate North America, Europe, Japan and Other values.
6. Use the remove control in a comparison card or **Clear selection** to reset.

Only two releases can be selected at once; selecting a third replaces the older selected record. Changing shared filters clears the selection. On narrow screens scroll the table horizontally to see all columns.

The comparison is between recorded releases, not franchise-wide revenue. The screenshot shows the table before selections are made; the steps describe the comparison panel implemented in the interface.

## 6. Sales Prediction

![Sales Prediction input form and model estimate area](screenshots/after-ui-Sales%20Prediction.png)

*Figure 4. Sales Prediction showing independent game attributes, estimate area, reset control and held-out performance section.*

### 6.1 Generate a historical estimate

1. Open **Sales Prediction**.
2. In **Game attributes**, choose or enter a platform, genre and publisher.
3. Enter a release year in the allowed range 1980–2100.
4. Select **Estimate sales**.
5. Wait for the model response. Read the estimated global copies and any warning/limitation text in **Model estimate**.
6. Select **Reset prediction** to clear the inputs and restore the default year 2015.

Use the Notebook 04 demonstration to check the workflow:

| Input | Example |
|---|---|
| Platform | PS4 |
| Genre | Action |
| Publisher | Ubisoft |
| Release year | 2015 |

The saved notebook demonstrates approximately **0.411M copies** using its exported artifact. The 2015 input is outside training through 2013, so the training-period warning is expected. Actual output can differ if the model artifact changes. The screenshot shows the ready-to-predict state; it does not show a generated result.

### 6.2 Understand the performance and warnings

The held-out notebook results are:

| Metric | Value |
|---|---:|
| Forest MAE | 0.4492M |
| Median baseline MAE | 0.4630M |
| Forest RMSE | 1.0635M |
| Forest R² | 0.1696 |

MAE means an average absolute error of approximately 449,161 copies in the saved test results, not that every estimate has that error. R² is not a classification accuracy percentage. The model trained on releases through 2013 and was tested on 2014–2015 releases. An unseen category receives a warning, and years beyond 2015 receive an additional warning about unvalidated estimates.

The model does not know marketing spend, development budgets, franchise strength or contemporary market changes. Go to [Data and Model Evaluation](data-and-model.md) for the model's training and limitations.

## 7. Ask GameScope

![Ask GameScope welcome screen and suggested prompts](screenshots/after-ui-Ask%20GameScope.png)

*Figure 5. Research assistant with suggested questions and New conversation control.*

### 7.1 Ask numerical and general questions

1. Select **Ask GameScope**.
2. For numerical market calculations, set the shared filters if required.
3. Choose one of the suggested prompts, or type a question in the text box and select **Send**.
4. Wait while the interface retrieves evidence or computes data.
5. Read the mode label and answer. For numerical replies, inspect the scope, rankings, regions and release-year series.
6. Expand the numbered source accordions and select **Open source** to inspect provenance.
7. Select **New conversation** to clear the locally displayed messages. It does not reset shared market filters.

Suggested example prompts:

| Prompt | Expected type of response |
|---|---|
| Which genre has the highest global sales? | Dataset calculation and ranked breakdown |
| Show historical sales trends for Action games. | Calculated historical sales scoped to Action, if no conflicting active filter |
| Explain how the Random Forest predicts sales. | General explanatory, source-grounded response when generation is available |
| What factors influence game sales? | General explanation based on retrieved evidence, when generation is available |

Selected filters take precedence over inferred categories for calculations. The assistant's numerical intent and scope inference are limited, so use explicit filters for precise comparisons. The interface displays a conversation but sends each question and current filters independently; do not assume follow-up questions inherit prior conversational context.

### 7.2 Understand the response labels

| UI label | Meaning |
|---|---|
| Calculated from the dataset | Deterministic Pandas calculation, not LLM-generated figures |
| Generated with retrieved evidence | Generated answer accepted by the configured RAG checks |
| Evidence-only fallback | Useful retrieved excerpts without a generated answer |
| Insufficient evidence | No suitable supporting passages available |
| Out of scope | Question is outside the assistant's supported game-market/model domain |

A successful dataset calculation does not establish that the language model works. During Phase A local checks, calculated responses and evidence-only fallback were observed; generation was unavailable in that local environment. See [deployment troubleshooting](deployment.md) for the provider connection diagnosis and owner-approved configuration options.

### 7.3 Use evidence responsibly

- Check whether the sources actually support the answer; a citation label alone is not proof of correctness.
- Never provide passwords, keys, private records or sensitive questions. General questions and source excerpts may be sent to the configured hosted provider.
- Do not treat the historical dataset as live market research or use an assistant answer as a guaranteed forecast.

## 8. Mobile use

| Mobile Market Overview | Mobile navigation |
|:---:|:---:|
| ![Mobile overview with stacked filters and KPI cards](screenshots/after-ui-Mobile%20Overview.png) | ![Open mobile navigation drawer](screenshots/after-ui-Mobile%20Sidebar.png) |

*Figure 6. Responsive dashboard and navigation drawer from the Phase A mobile checks.*

1. Use the menu button in the header to open the drawer.
2. Choose the relevant workspace. The drawer closes after navigation.
3. Scroll the page vertically to see stacked charts and cards. Scroll wide tables horizontally when needed.
4. Close the drawer with its X button, outside backdrop or Escape on a connected keyboard.

The navigation and content adapt to narrow screens, but formal accessibility and edge-case verification are separate quality tasks. Do not interpret these two screenshots as a full device/browser accessibility audit.

## 9. Quick classroom demonstration

| Step | Demonstrate | Explain |
|---|---|---|
| 1 | Open Market Overview and apply/reset a genre filter | Historical records, copy units, cumulative sales by release cohort |
| 2 | Open EDA Insights and scroll to diagnostics | Skewness, median, incomplete reviews, held-out model errors |
| 3 | Search and compare two game releases | Game/platform observations and regional sales |
| 4 | Run the historical prediction example | Saved preprocessor, forest and historical scope warnings |
| 5 | Ask a numerical question | Pandas calculation and selected scope |
| 6 | Ask a general explanatory question and inspect sources | Generated vs evidence-only mode; never mislabel fallback as generation |
| 7 | Demonstrate the mobile drawer | Responsive workspace navigation |

Before a live demonstration, verify the backend readiness and model/provider behavior separately. If production is unavailable, use the authorized local environment described in the [setup guide](application_setup.md).

## 10. Common user problems

| Problem | What to do |
|---|---|
| API unavailable / loading error | Check local backend is running or the hosted service is ready; use Retry where available |
| No matching releases | Reset filters, broaden search or select a less restrictive year range |
| Unexpectedly small set | Check publisher and custom year filters as well as search |
| Empty score chart | Selected releases may lack ratings; missing scores are not zero |
| Prediction unavailable | Check trained model artifact and backend readiness |
| Unseen-category or future-year warning | Use a known historical category for the demo and interpret uncertain estimates carefully |
| Evidence-only fallback | Open available sources; owner should verify configured provider before demonstrating full generation |
| Slow first request | Wait for service startup, artifact/model loading or initial RAG indexing; see the deployment guide |

## 11. Contributions and acknowledgments

### 11.1 Project team

This is a two-member university project with shared responsibility for understanding the complete application. The following overview records contributions established in the project collaboration; it is not an exhaustive assignment of every source line.

| Contributor | Documented responsibilities |
|---|---|
| Afnan Fatima | Data inspection, cleaning and exploratory-analysis revision contributions; Phase A redesign of the frontend workspaces and responsive interface, design audit and screenshot evidence; Phase B project documentation (README, architecture, API, data/model, deployment and this user guide) |
| Abdullah (repository owner) | Repository maintenance and coordination of the integrated project; partner contribution guidance, review and merge of approved changes, including the Phase A redesign |

Review the [repository commit history](https://github.com/Abdullah7133/Gamescope/commits/main/) and PR records for specific implementation authorship. Contribution descriptions should be confirmed by both members before submission. The project uses the existing jointly maintained analytics, prediction, RAG and deployment implementation; Phase B does not claim to have authored or retrained these components.

### 11.2 Data and research sources

- [Video Game Sales with Ratings — Kaggle](https://www.kaggle.com/datasets/rush4ratio/video-game-sales-with-ratings): historical dataset extending Gregory Smith's VGChartz sales data with Metacritic review information; ESRB classification is documented in the [data dictionary](data_dictionary.md).
- [Dataset knowledge note](../knowledge_base/01_dataset.md): dataset provenance and qualifications.
- [ESA purchasing factors note](../knowledge_base/02_esa_purchasing.md) and [ESA preferences note](../knowledge_base/03_esa_preferences.md): research context; consult the original source references in each note. Survey findings should not be mistaken for global recorded sales.
- [Market terms](../knowledge_base/04_market_terms.md) and [model note](../knowledge_base/05_model.md): project-specific interpretation and model limitations.
- [Cleaning report](data_cleaning.md), [EDA findings](eda_findings.md) and [ML notebook](../notebooks/04_machine_learning.ipynb): project methodology and evidence.

### 11.3 Software, design and AI assistance

GameScope uses Python, Pandas, NumPy, Matplotlib, Seaborn, scikit-learn, FastAPI, React, Vite, Recharts, LangChain, FAISS and optional Ollama/Gemini integration. Software dependencies remain subject to their respective licenses.

The redesigned interface uses approved desktop and mobile design references, controller/landscape artwork and Barlow Condensed and Roboto typography. Font license notices are retained in [Barlow Condensed OFL](../frontend/src/sidebar-assets/OFL.txt) and [Roboto OFL](../frontend/src/sidebar-assets/Roboto-OFL.txt). See the [UI redesign record](ui-redesign.md) for the design approval and before/after screenshots.

AI assistance supported drafting, coding guidance and documentation preparation. The students remain responsible for reviewing, testing, explaining and approving submitted work.

## 12. Related documentation

- [Project README](../README.md)
- [System architecture](architecture.md)
- [API reference](api.md)
- [Data pipeline and model evaluation](data-and-model.md)
- [Deployment and troubleshooting](deployment.md)
- [Windows application setup](application_setup.md)

The guide was checked against the redesigned React controls, supplied FastAPI/analytics/prediction/assistant code, saved Notebook 04 outputs and the existing seven Phase A screenshots and filenames. No new hosted deployment, generation test or screenshots were produced for this guide; examples of interactive actions describe the implementation and distinguish existing screenshot states from expected results.
