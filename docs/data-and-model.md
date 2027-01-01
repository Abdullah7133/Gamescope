# GameScope — Data Pipeline and Model Evaluation

## 1. Purpose and scope

GameScope combines historical video game market analysis with a regression model that estimates global sales from game attributes available before release. This document consolidates the implemented data preparation, exploratory analysis, model selection, hold-out evaluation and runtime integration for the project.

It describes the current notebooks and their saved outputs. It does not introduce new cleaning rules, retrain the model or alter the exported artifacts.

### 1.1 Source documents

| Source | Role |
|---|---|
| [Notebook 01 — Data Inspection](../notebooks/01_data_inspection.ipynb) | Initial profiling, identity checks, missingness and quality investigation |
| [Notebook 02 — Data Cleaning](../notebooks/02_data_cleaning.ipynb) | Implemented cleaning rules, integrity checks and reproducible export |
| [Notebook 03 — Exploratory Analysis](../notebooks/03_exploratory_analysis.ipynb) | Descriptive statistics, visualizations, market comparisons and research findings |
| [Notebook 04 — Machine Learning](../notebooks/04_machine_learning.ipynb) | Feature selection, chronological validation, tuning, final test and model export |
| [Data dictionary](data_dictionary.md) | Variable definitions, units and raw data profile |
| [Cleaning and validation report](data_cleaning.md) | Detailed decisions, audit and recorded reproducibility evidence |
| [EDA findings](eda_findings.md) | Detailed analytical conclusions and limitations |

## 2. Dataset and unit of observation

### 2.1 Provenance

The project uses the [Video Game Sales with Ratings dataset on Kaggle](https://www.kaggle.com/datasets/rush4ratio/video-game-sales-with-ratings). Its documentation describes an extension of Gregory Smith's VGChartz sales dataset with additional Metacritic rating and review information and ESRB content ratings. See the data dictionary for the documented attribution and scope of source verification.

Each row represents a recorded game/platform release rather than necessarily a unique game title. The candidate identifier is the combination of `Name`, `Platform` and `Year_of_Release`; it is not guaranteed to be unique.

GameScope expresses sales in **millions of copies**, following its dataset and application convention. These are observed historical sales volumes, not revenue or profit. The filename identifies a December 2016 snapshot; exact collection timing and the source's rounding procedure were not independently confirmed during the documented inspection.

### 2.2 Variable groups

| Group | Fields | Purpose |
|---|---|---|
| Identity and release | Name, Platform, Year_of_Release, Genre, Publisher, Developer | Identify releases and describe market categories |
| Regional sales | NA_Sales, EU_Sales, JP_Sales, Other_Sales | Regional historical market comparisons |
| Global sales | Global_Sales | Main analytical measure and regression target |
| Reviews | Critic_Score, Critic_Count, User_Score, User_Count | Post-release analytical associations and coverage |
| Content classification | Rating | ESRB category |

### 2.3 Data profile

| Metric | Value |
|---|---:|
| Release records | 16,719 |
| Columns | 16 |
| Distinct non-null titles | 11,562 |
| Platforms | 31 |
| Genres | 12 |
| Cleaned publisher labels | 580 |
| Identified publishers (excluding Unknown) | 579 |
| Recorded global sales | 8,920.30 million |
| Raw observed release-year range | 1980–2020 |
| Historical chart eligibility | 1980–2016 (16,446 records) |

The raw observed year range includes four unverified post-2016 records; the historical chart eligibility range is deliberately narrower.

## 3. End-to-end data lineage

```mermaid
flowchart TD
    RAW["Raw Kaggle CSV: 16,719 × 16"] --> I["Notebook 01: inspection"]
    I --> RULES["Evidence-based cleaning decisions"]
    RAW --> C["Notebook 02: cleaning + 16 integrity checks"]
    RULES --> C
    C --> CLEAN["Cleaned CSV: 16,719 × 16"]
    CLEAN --> EDA["Notebook 03: EDA"]
    CLEAN --> ML["Notebook 04: eligibility + chronological splits"]
    ML --> ART["Joblib model and fitted preprocessor"]
    CLEAN --> ANA["FastAPI market analytics + diagnostics"]
    ART --> PRED["FastAPI inference + diagnostics"]
    ANA --> UI["React dashboard / assistant numerical answers"]
    PRED --> UI
```

| Artifact | Repository-relative location |
|---|---|
| Raw dataset | `data/raw/Video_Games_Sales_as_at_22_Dec_2016.csv` |
| Validated cleaned dataset | `data/processed/cleaned_video_games.csv` |
| Exported trained model | `backend/ml/game_sales_model.joblib` |

The raw data is preserved and the cleaned version is written separately. The data files and model artifact are generated or obtained locally and are excluded from Git. The notebooks are the source of the data and model methodology; the application reads the resulting artifacts rather than retraining on each request.

## 4. Data inspection and quality findings

Notebook 01 follows four investigation stages: I1 record identity, I2 missingness and placeholders, I3 validity and distributions, and I4 proposed cleaning decisions. Inspection precedes permanent transformation.

| Finding | Evidence | Consequence |
|---|---|---|
| Exact duplicate rows | 0 | No automatic deduplication justified |
| Repeated titles | 2,806 distinct repeated non-null titles | Same title can appear on multiple platforms |
| Repeated candidate identities | 4 records in 2 groups | Investigate conflicting sales and missing names rather than delete |
| Missing names / genres | 2 each | Retain general sales information; exclude unavailable categories when required |
| Missing release years | 269 | Exclude from year-specific and chronological model subsets |
| Years after 2016 | 4 | Flag as unverified; retain raw/cleaned observations |
| Missing user score placeholders | 2,425 `tbd` values | Convert to numerical missingness |
| Missing publisher values | 54, plus 201 existing Unknown labels | Standardize to Unknown, not an identified company |
| Review coverage | 8,582 missing critic scores; 9,129 unavailable user scores after conversion | Avoid globally dropping unrated records |
| High-sales outliers | 1,892 above IQR upper fence | Preserve potentially legitimate blockbusters |

Identity investigation found two conflicting Madden NFL 13 PS3 2012 observations and two unnamed GEN 1993 observations with matching incomplete identity metadata. Neither matching names nor matching candidate identifiers establish duplication. All four records remain documented and retained.

### 4.1 Missingness and possible selection bias

Review availability varies by time and platform. For example, all 219 records in 1995 lack both critic and user scores, while 30.24% of the 939 records in 2005 lack critic scores. User-score missingness is 76.02% for Nintendo DS (2,152 records) versus 20.94% for PC (974 records). These observations indicate risk of selection bias, not a proven cause.

| Rating availability strategy | Retained records | Retention |
|---|---:|---:|
| All sales records | 16,719 | 100.00% |
| Available critic scores | 8,137 | 48.67% |
| Available user scores | 7,590 | 45.40% |
| Both scores available | 7,017 | 41.97% |

Requiring both scores would remove 9,702 records (58.03%), despite complete sales columns. General sales analysis therefore retains all records; review-specific analysis uses the relevant available-score subset and reports sample size.

## 5. Cleaning and validation (Notebook 02)

### 5.1 Implemented C1–C7 pipeline

| Step | Implemented action |
|---|---|
| C1 — Normalize types | Strip text whitespace (29 names, 2 publishers); convert user scores to numeric with `tbd` represented as missing; convert release year and review counts to nullable Int64 |
| C2 — Missingness | Fill only 54 missing publishers with Unknown; retain other unavailable values. No fabricated scores or review counts |
| C3 — Duplicates and invalid records | Check exact duplicates, candidate identities, sales, scores and review counts; retain unresolved identity and year cases |
| C4 — Outliers | Flag and investigate high sales using IQR; use temporary sensitivity subsets only |
| C5 — Regional consistency | Compare reported global sales with the sum of four regions under a documented rounding tolerance |
| C6 — Audit | Compare raw/cleaned dimensions, types, missingness, categories and all sales data; execute integrity assertions |
| C7 — Export | Write CSV without an index; reload with expected types, compare frames, record checksums and verify raw file unchanged |

The final text columns use string dtype, release year and review counts use nullable integers, and sales and score columns use float64. Reading a CSV without explicit dtypes may produce floating-point year/count columns again; CSV does not preserve pandas dtype metadata.

### 5.2 Outlier and regional consistency decisions

Global sales are highly right-skewed (mean 0.5335M, median 0.17M, maximum 82.53M, skewness 17.378). Q1 = 0.06M, Q3 = 0.47M, IQR = 0.41M and the upper fence is 1.085M. All 1,892 flagged records (11.32%) remain in the cleaned dataset. Temporary removal of IQR outliers reduced the mean to 0.2293M and median to 0.14M; those results were sensitivity analysis, not cleaning.

A 0.025M absolute tolerance was adopted for regional consistency (assuming five independently rounded values at 0.01M precision, each with at most 0.005M rounding error). There were 12,191 exact matches and 4,528 nonzero differences within tolerance, with no difference exceeding it. The maximum absolute difference was 0.02M.

The regional aggregate of 8,916.06M differs from reported global sales of 8,920.30M by 4.24M. The project retains the reported values; it does not force regional totals to equal global sales.

### 5.3 Before-and-after audit

| Metric | Raw | Cleaned |
|---|---:|---:|
| Records | 16,719 | 16,719 |
| Columns | 16 | 16 |
| Missing cells | 46,716 | 49,087 |
| Exact duplicate rows | 0 | 0 |
| Global sales (million copies) | 8,920.30 | 8,920.30 |
| Missing publishers | 54 | 0 |
| Unavailable user scores represented as null | 6,704 | 9,129 |

The missing-cell increase of 2,371 is exactly 2,425 placeholder conversions minus 54 publisher fills. It does not represent dropped rows.

The notebook reports **16/16 integrity checks passed**, including raw-data preservation, dimensions, data types, expected missingness positions, sales preservation, valid score/sales/count ranges, regional tolerance and whitespace/publisher standardization. The cleaning report records two independent full notebook executions matching the baseline output and checksums. B3 reviewed that recorded evidence without rerunning the notebooks.

## 6. Exploratory data analysis (Notebook 03)

EDA uses the validated cleaned CSV, Pandas, NumPy, Matplotlib and Seaborn. Saved notebook outputs and the EDA findings document cover eight analytical stages and multiple charts; the uploaded notebook contains 19 saved PNG figure outputs.

### 6.1 Findings and implications

| Stage | Observed evidence | Interpretation and constraint |
|---|---|---|
| E1 — Distribution | Mean 0.534M vs median 0.170M; skewness 17.378 | Report median alongside mean; consider log target for ML |
| E2 — Market performance | Action: 1,745.27M total across 3,370 records; Platform genre median: 0.270M; PS2: 1,255.64M total | Total sales depend on release counts; compare typical sales and sample sizes |
| E3 — Regions | North America: 49.38% of regional sales; Role-Playing: 27.40% of Japanese known-genre sales | Historical differences, not current consumer preference measures |
| E4 — Ratings | Critic correlation with sales: Pearson 0.2455 / Spearman 0.3940 (8,137); user: 0.0881 / 0.1501 (7,590) | Different available-score subsets; no causal interpretation |
| E5 — Genre/platform | Action on PS3: 301.55M across 380 releases; Shooter on XOne: median 1.100M across 38 | 162 of 293 combinations have fewer than 30 records; compare sample size |
| E6 — Historical trends | 2008 release cohort: 1,427 records, 671.79M total | Cohort sales accumulated by the snapshot, not calendar-year transactions |
| E7 — Correlation | NA and global sales Pearson ≈ 0.94; EU and global ≈ 0.90 | Regional sales are target components and would leak information into prediction |
| E8 — Publisher concentration | Top 10 identified publishers: 70.62% of identified-publisher sales | Descriptive hypothesis supported; not a significance test or current ownership map |

Regional totals and shares use the sum of the four regions (8,916.06M) as denominator. Within-region genre shares use records with known genres. Publisher rankings exclude the 255 Unknown records; identified publishers account for 8,871.09M in recorded sales. EDA year-based calculations exclude 269 missing-year and four post-snapshot records, leaving 16,446.

### 6.2 Visualization coverage

The notebook includes global sales distribution/boxplot/log-transformed distribution, ranking charts, regional comparisons and genre heatmap, rating scatterplots, genre-platform heatmap, release-year series and platform lifecycles, Pearson/Spearman correlation matrices, and publisher concentration. Charts illustrate observed relationships and analytical hypotheses; they do not establish causation or provide predictive confidence intervals.

## 7. Machine learning problem and leakage safeguards

### 7.1 Objective

Predict the historical `Global_Sales` value in millions of copies using attributes that can be known before a game's release. This is a supervised regression problem, not classification.

| Variable | Final role | Reason |
|---|---|---|
| Platform | Input | Release platform |
| Genre | Input | Product category |
| Year_of_Release | Input | Historical release timing |
| Publisher | Input | Publishing label |
| Global_Sales | Target | Numerical sales outcome |
| NA_Sales, EU_Sales, JP_Sales, Other_Sales | Excluded | Components of the target; direct leakage |
| Critic_Score, Critic_Count, User_Score, User_Count | Excluded | Post-release observations unavailable for the intended pre-release task |
| Developer | Initially investigated, not selected | 6,623 missing values and 1,696 observed labels; final feature set omits it |
| Name, Rating | Not selected | Not included in the final four-feature model |

The model does not require a name or review score. Unknown publishers are preserved as a category, not treated as an identified company. Rows with missing Genre or Year_of_Release are excluded for model eligibility rather than modifying the cleaned dataset.

### 7.2 Eligibility and period-based split

| Stage | Records |
|---|---:|
| Full cleaned data | 16,719 |
| After dropping missing Genre or Year_of_Release | 16,448 |
| After restricting years to 1980–2015 | 15,942 |
| Excluded for ML in total | 777 |

The eligible model subset excludes 2016 because it is the most recent snapshot-era cohort, and also excludes unverified later years. Historical EDA can still display 2016: its purpose is descriptive, not final hold-out evaluation.

| Set | Years | Records | Purpose |
|---|---|---:|---|
| Development training | 1980–2012 | 14,211 | Fit candidate models and development encoder |
| Validation | 2013 | 544 | Compare models and select maximum tree depth |
| Final training | 1980–2013 | 14,755 | Refit selected model and preprocessor; combines development + validation |
| Reserved test | 2014–2015 | 1,187 | Final comparison with training-median baseline |

Final training and test total 15,942, with no overlap in release years. The chronological split is designed to assess later releases rather than random mixtures of time periods. It does not guarantee that related titles/franchises never appear in multiple periods, nor does it eliminate unequal sales accumulation windows.

### 7.3 Preprocessing

The notebook uses a scikit-learn `ColumnTransformer` with `OneHotEncoder(handle_unknown="ignore")` for Genre, Platform and Publisher, with the numeric release year passed through unchanged. Encoders are fitted only on development training data during validation and only on the final training set for final evaluation. The final train/test encoding has 578 columns in the notebook.

The exported original-variable order is `Platform`, `Genre`, `Year_of_Release`, `Publisher`. Unknown categories at inference are represented by an all-zero encoding for that field; the API provides a warning rather than treating novelty as reliable evidence.

## 8. Model development and validation

### 8.1 Baseline and candidate regressors

The median baseline is a `DummyRegressor(strategy="median")` that predicts the training median (0.18M in the recorded notebook). This establishes a meaningful comparison for a heavily skewed target. Candidate Decision Tree and Random Forest regressors are evaluated on the same chronological validation subset.

| Candidate (2013 validation) | MAE (M) ↓ | RMSE (M) ↓ | R² ↑ |
|---|---:|---:|---:|
| Median baseline | 0.5965 | 1.7300 | -0.0849 |
| Decision Tree, depth 8 | 0.6325 | 1.6263 | 0.0412 |
| Random Forest, depth 8, raw target | 0.6184 | 1.5723 | 0.1038 |
| Random Forest, depth 8, log target | 0.5789 | 1.6257 | 0.0418 |

The log-target forest was selected because it had the lowest validation MAE among the four initial candidates. The raw-target forest had better validation RMSE and R²; this distinction makes the choice of MAE as the primary metric explicit.

### 8.2 Log transformation and tuning

The notebook learns the target as `np.log1p(Global_Sales)` and converts predictions back with `np.expm1` before computing error in millions of copies. This compresses the influence of large values during training but does not remove blockbuster observations. The inverse transformation does not guarantee an unbiased mean estimate on the original scale.

The tuning loop compares depth values 4, 6, 8 and 12 on the 2013 validation subset, keeping 100 trees and random state 42.

| Maximum tree depth | Validation MAE (M) | Validation RMSE (M) | Validation R² |
|---|---:|---:|---:|
| 4 | 0.5750 | 1.6446 | 0.0195 |
| 6 | 0.5746 | 1.6265 | 0.0409 |
| 8 | 0.5789 | 1.6257 | 0.0418 |
| 12 | 0.5742 | 1.6080 | 0.0627 |

Depth 12 minimizes validation MAE among the tested configurations. The selection is based on validation, not the 2014–2015 test period.

### 8.3 Selected model

| Setting | Value |
|---|---|
| Algorithm | RandomForestRegressor |
| Number of trees | 100 |
| Maximum depth | 12 |
| Random state | 42 |
| Parallel jobs | -1 |
| Target transform | log1p |
| Primary selection metric | MAE |

The selected forest and final preprocessor are refitted on all 14,755 eligible records through 2013. The held-out 2014–2015 records are then used for final evaluation.

## 9. Held-out model evaluation

### 9.1 Metrics

- **MAE (mean absolute error):** average absolute difference between actual and predicted sales; lower is better.
- **RMSE (root mean squared error):** root mean squared residual; penalizes larger errors more strongly; lower is better.
- **R²:** fraction of target variance accounted for relative to the test-set mean reference; can be negative; higher is generally better. It is not a percentage of predictions classified correctly.

All errors are computed after `expm1` returns predictions to the original scale.

### 9.2 Final results on 1,187 test records (2014–2015)

| Metric | Median baseline | Tuned Random Forest | Improvement |
|---|---:|---:|---|
| MAE (million copies) | 0.4630 | 0.4492 | ~2.99% lower |
| RMSE (million copies) | 1.2115 | 1.0635 | ~12.2% lower |
| R² | -0.0776 | 0.1696 | +0.2472 |

The exact saved final-model output is MAE **0.44916148725421345**, RMSE **1.0634893731599566** and R² **0.16960612952926946**. The table follows Notebook 04's four-decimal reporting convention; improvement percentages are approximate.

The final MAE corresponds to about 449,161 copies per prediction in mean absolute error. RMSE remains over one million copies, indicating that larger errors matter. The model accounts for about 16.96% of variation relative to the test-set mean reference; it outperforms the baseline, but substantial variation remains unexplained. This is modest predictive evidence rather than proof of high accuracy.

The notebook includes an actual-versus-predicted scatterplot with an identity line. The dashboard's diagnostics endpoint also computes fixed-period MAE, baseline MAE, actual/estimate points, residual bins and grouped feature importance from the loaded artifacts. Runtime diagnostics do not return RMSE or R²; consult the notebook for those metrics. Feature importance is descriptive of the fitted model, not a causal measure.

## 10. Export, reproducibility and API integration

### 10.1 Exported artifact

Notebook 04 saves a Joblib dictionary containing:

| Key | Content |
|---|---|
| model | Selected fitted Random Forest |
| preprocessor | Fitted final ColumnTransformer |
| features | Original four-column feature order |
| target | Global_Sales |
| target_transform | log1p |
| sales_unit | millions |
| sklearn_version | Training environment's scikit-learn version |

The notebook reloads the artifact, transforms five held-out inputs and checks reloaded estimates against the original estimates with `np.testing.assert_allclose`. Its saved output reports **Model verification passed**.

### 10.2 Runtime inference

```mermaid
flowchart LR
    FORM["Platform / Genre / Publisher / Year"] --> POST["POST /api/predict"]
    POST --> CHECK["Validate input + model schema / version"]
    CHECK --> PRE["Transform with fitted encoder"]
    PRE --> RF["Random Forest predict"]
    RF --> INV["expm1 + non-negative output"]
    INV --> RESP["Millions, approximate copies, warnings"]
```

The FastAPI service loads only the trusted saved bundle, checks schema/feature order/target transform and requires matching scikit-learn version. It applies the saved preprocessor and inverse transform, rejects non-finite estimates and clips the result to zero minimum. The API does not retrain the model.

The saved notebook demonstration for PS4 / Action / Ubisoft / 2015 returns approximately **0.411 million copies**. This is a historical model estimate for a year beyond training, not an actual observed game sale or a guaranteed result for other artifacts. The API accepts years 1980–2100 but warns outside training through 2013 and additionally beyond the held-out test period ending in 2015.

See [API reference](api.md), [system architecture](architecture.md) and [Windows setup](application_setup.md) for runtime details.

## 11. Limitations and responsible interpretation

| Limitation | Consequence |
|---|---|
| Historical snapshot | Does not represent contemporary digital sales, new platforms or changing market conditions |
| Unequal sales accumulation | Recent release cohorts may have shorter observation windows; predictions are not fixed-horizon sales forecasts |
| Sparse or selectively available reviews | Rating associations may not generalize to all games |
| Unresolved identities and years | Some observations remain uncertain; eligible subsets differ by analytical task |
| Skewed sales and blockbuster values | Mean and model errors can be heavily influenced by extreme games |
| Limited pre-release features | Marketing, budget, franchise strength and anticipation are absent |
| Novel categories and tree extrapolation | Predictions for unseen publishers/platforms or future years can be unreliable |
| Limited chronological validation | One validation year and two test years; no proof of broader future generalization |
| No calibrated uncertainty interval | Point estimates should not be interpreted as bounds or guaranteed forecasts |

Possible future work includes updated data with consistent sales observation windows, richer pre-release features, more extensive chronological cross-validation, additional regression methods and calibrated prediction intervals. These are proposed improvements, not implemented features.

## 12. Verification and reproduction

1. Obtain the original CSV from the attributed source.
2. Execute notebooks 01 and 02 to inspect, clean and validate the data; check the 16 integrity assertions and exported CSV.
3. Execute notebook 03 and review chart sample sizes and denominators.
4. Execute notebook 04 with compatible dependencies, verify eligible counts, hold-out metrics and export/reload parity.
5. Start the integrated backend using the [setup guide](application_setup.md) and check `/api/ready`, `/api/diagnostics` and `/api/predict`.

### 12.1 Documentation evidence

B3 cross-checked the four supplied notebooks, their stored outputs, the three existing data/EDA documents and the prediction/diagnostics implementation already reviewed for B2. Saved results confirm the reported cleaning checks, chronological counts, model-selection tables and final evaluation. No actual CSV or Joblib artifact was supplied for B3, so this documentation review did not execute notebooks, regenerate checksums, refit the model or independently repeat real-data evaluation. Existing source documents and notebook outputs remain unchanged.

GameScope's data pipeline preserves historical evidence for descriptive analysis, applies a deliberately narrower eligibility policy for model training and communicates the limitations of historical estimates. The objective is transparent market intelligence and reproducible educational modeling, not a guaranteed commercial forecasting service.
