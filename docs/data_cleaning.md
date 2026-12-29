# GameScope — Data Cleaning and Validation Report

## 1. Overview

**Project:** GameScope — Video Game Market Intelligence

**Dataset:** Video Game Sales with Ratings

**Raw records:** 16,719

**Original columns:** 16

**Stage:** Data Cleaning Revision

**Status:** Implemented and validated — Pending partner PR approval

This report documents the cleaning strategy implemented in `02_data_cleaning.ipynb`, based on evidence collected in `01_data_inspection.ipynb`.

The objective is to improve data quality while preserving legitimate observations, maintaining dataset coverage and minimizing unnecessary information loss.

All 16,719 records and 16 columns were retained. The raw dataset was preserved and the cleaned dataset was exported separately.

## 2. Cleaning Objectives

- Preserve the original raw dataset.

- Standardize inconsistent data types and text placeholders.

- Investigate potential duplicate records.

- Handle missing information appropriately.

- Validate numerical ranges.

- Preserve legitimate high-selling games.

- Minimize potential selection bias.

- Maintain reproducibility and transparency.

## 3. Implemented Cleaning Decision Table

| Data Quality Issue | Affected Records | Implemented Action | Rationale | Potential Downside |
|---|---:|---|---|---|
| Missing game names | 2 | Investigated and retained both records | Game names are important for record identification | Removal may discard valid sales information |
| Repeated complete candidate identity | 2 | Investigated conflicting sales; retained both records | Matching name, platform and year does not prove duplication | Unresolved duplicates may influence totals |
| Missing release years | 269 | Retained; exclude from year-based analysis | Preserves useful sales information | Historical analyses will contain fewer records |
| Release years after 2016 | 4 | Flagged and investigated; retained pending verification | May represent scheduled releases or metadata inconsistencies | Unverified years may distort temporal analysis |
| TBD user scores | 2,425 | Converted all 2,425 placeholders to NaN | Enables numerical score analysis | Original placeholder meaning must be documented |
| Missing user scores | 6,704 | Retained as missing | Avoids inventing ratings | Rating-based sample sizes are reduced |
| Total unavailable user scores | 9,129 | Retained; use available-score subsets where required | Prevents unnecessary loss of sales records | Rating coverage remains unequal |
| Missing critic scores | 8,582 | Retained as missing | Avoids unnecessary deletion or imputation | Critic-based analyses have reduced coverage |
| Missing critic counts | 8,582 | Retained as missing | Missing review counts do not represent zero reviews | Limits review-count analysis |
| Missing user counts | 9,129 | Retained as missing | Preserves the distinction between zero and unavailable counts | Limits user engagement analysis |
| Missing publishers | 54 | Filled 54 missing values with Unknown | Supports consistent categorical handling | Publisher-specific information remains unavailable |
| Unknown publishers | 201 | Retained as unavailable publisher information | Unknown is a placeholder rather than an identified publisher | Reduces publisher-specific analytical coverage |
| Missing genres | 2 | Retained; exclude from genre-specific analysis | Preserves other available information | Genre-based sample sizes may differ |
| Missing developers | 6,623 | Retained as missing | Avoids inventing developer information | Developer comparisons have incomplete coverage |
| Missing age ratings | 6,769 | Retained as missing | Missing age ratings do not indicate a particular classification | Limits age-rating analysis |
| Negative sales values | 0 | Validated nonnegative sales | Sales must not be negative | No current records require removal |
| Invalid critic scores | 0 | Validated the 0–100 range | Ensures numerical consistency | No current records require removal |
| Invalid numeric user scores | 0 | Validated the 0–10 range | Ensures numerical consistency | No current records require removal |
| Potential global sales outliers | 1,892 | Retained all flagged observations | High sales may represent legitimate blockbuster games | Extreme values influence means and model performance |
| Extra whitespace in Name | 29 | Stripped leading and trailing whitespace | Improves record identity consistency | May reveal additional candidate duplicates |
| Extra whitespace in Publisher | 2 | Stripped leading and trailing whitespace | Improves publisher grouping | Category counts may change |
| Rare publisher labels | 188 distinct labels | Retained labels | Preserves market coverage | Small samples limit comparisons |
| Uncommon rating categories | 15 | Retained uncommon labels identified during inspection | Preserves historical classifications | Small samples limit comparisons |

Affected record counts may overlap and must not be added together to estimate total affected rows.

## 4. Record Identity and Duplicate Handling

The candidate record identity used for investigation consists of:

- Name

- Platform

- Year_of_Release

Repeated game names alone do not establish duplication because the same game may be released on multiple platforms.

Two records share a complete candidate identity for Madden NFL 13 on PS3 in 2012 but contain conflicting sales values.

Two additional records share an incomplete candidate identity because their game names are missing.

These records require further investigation. No duplicate removal is currently justified solely by matching candidate identity fields.

No exact duplicates were found and no records were removed.

Candidate identities were checked after whitespace standardization. The two Madden NFL 13 records (indices 604 and 16233) report global sales of 2.56 and 0.01 million. The two unnamed records (indices 659 and 14246) share GEN, 1993 and Acclaim metadata and report 2.39 and 0.03 million in global sales. All four remain unresolved and were retained.

Range checks found zero negative sales, out-of-range critic or user scores, negative review counts or nonpositive available years. Four release years after 2016 were flagged and retained pending source verification; 269 release years remain missing.

## 5. Missing Rating Strategy Comparison

| Strategy | Remaining Records | Removed Records | Retained Percentage |
|---|---:|---:|---:|
| Retain all records | 16,719 | 0 | 100.00% |
| Keep available critic scores only | 8,137 | 8,582 | 48.67% |
| Keep available user scores only | 7,590 | 9,129 | 45.40% |
| Keep both scores available | 7,017 | 9,702 | 41.97% |

Requiring both critic and user scores would remove 58.03% of the original dataset.

This level of removal is not appropriate for general sales-based analysis because all five sales columns contain complete data.

### Implemented Strategy

All records with unavailable ratings were retained for general analysis. No numerical scores were imputed. The 54 missing publishers were filled with `Unknown`, bringing unavailable publisher labels to 255 (including 201 existing labels). Exclude these labels from identified-publisher rankings.

For rating-specific investigations, select records with the relevant available scores and report the resulting sample sizes.

Numerical imputation, if required for machine learning, should be performed within the model training pipeline rather than globally during general data cleaning.

## 6. Potential Selection Bias

### Temporal Coverage

All 219 records released in 1995 have unavailable critic and user scores.

In comparison, critic score missingness among 939 records released in 2005 is 30.24%.

Deleting records with missing ratings could disproportionately remove historical games.

### Platform Coverage

User score missingness is 76.02% among 2,152 Nintendo DS records, compared with 20.94% among 974 PC records.

The difference is 55.08 percentage points.

Removing records with unavailable user scores could distort platform representation.

These observations indicate potential selection bias but do not establish the underlying cause of missing information.

## 7. Sales Distribution and Outlier Strategy

| Metric | Observed Value |
|---|---:|
| Mean global sales | 0.5335 million |
| Median global sales | 0.17 million |
| Maximum global sales | 82.53 million |
| Global sales skewness | 17.378 |
| IQR upper bound | 1.085 million |
| Potential statistical outliers | 1,892 |
| Outlier percentage | 11.32% |

Global sales are highly right-skewed.

Potential statistical outliers should not automatically be classified as incorrect observations.

Legitimate blockbuster games are important for market intelligence and should be retained.

Both mean and median should be reported when describing sales distributions.

The IQR calculation gave Q1 = 0.06, Q3 = 0.47, IQR = 0.41, lower fence = -0.555 and upper fence = 1.085 million. All 1,892 flagged records were retained. The notebook includes a boxplot and the following sensitivity comparison (sales in millions):

| Sample | Records | Mean | Median | Maximum | Skewness |
|---|---:|---:|---:|---:|---:|
| All records | 16,719 | 0.5335 | 0.17 | 82.53 | 17.3780 |
| Excluding top 10 temporarily | 16,709 | 0.5118 | 0.17 | 24.67 | 8.1979 |
| Excluding IQR outliers temporarily | 14,827 | 0.2293 | 0.14 | 1.08 | 1.5182 |

These subsets were used only for sensitivity analysis. Removing high-selling games would materially alter the sales distribution; no sales observations were deleted or capped.

## 8. Implemented Data Type Standardization

| Column | Final Data Type |
|---|---|
| Name | String |
| Platform | String |
| Year_of_Release | Nullable integer (Int64) |
| Genre | String |
| Publisher | String |
| NA_Sales | float64 |
| EU_Sales | float64 |
| JP_Sales | float64 |
| Other_Sales | float64 |
| Global_Sales | float64 |
| Critic_Score | float64 |
| Critic_Count | Nullable integer (Int64) |
| User_Score | float64 |
| User_Count | Nullable integer (Int64) |
| Developer | String |
| Rating | String |

Missing values must remain distinguishable from valid numerical zeros.

Text labels should be inspected and standardized without merging distinct legitimate categories.

## 9. Regional Sales Consistency Check

The four regional sales columns (NA, EU, JP and Other) were summed row-wise using `min_count=4` and compared with reported global sales. All 16,719 rows were comparable.

A tolerance of 0.025 million was adopted assuming rounding to the nearest 0.01 million for each of the four regional values and the global value (five possible rounding errors of 0.005 million each). The source rounding mechanism has not been independently confirmed.

| Result | Records |
|---|---:|
| Exact matches | 12,191 |
| Nonzero differences within tolerance | 4,528 |
| Differences beyond tolerance | 0 |
| Not comparable | 0 |

Absolute differences had a mean of 0.0027 million and maximum of 0.02 million. Aggregate regional sales were 8,916.06 million versus reported global sales of 8,920.30 million, a net difference of 4.24 million. No sales values were replaced or corrected.

## 10. Cleaning Audit and Validation

### 10.1 Overall comparison

| Metric | Raw | Cleaned |
|---|---:|---:|
| Records | 16,719 | 16,719 |
| Columns | 16 | 16 |
| Missing cells | 46,716 | 49,087 |
| Missing cells (%) | 17.46 | 18.35 |
| Exact duplicates | 0 | 0 |
| Global sales (millions) | 8,920.30 | 8,920.30 |

The net increase of 2,371 missing cells reflects 2,425 `tbd` conversions minus 54 publisher fills, not lost records. Whitespace was removed from 29 Name and 2 Publisher entries.

### 10.2 Column-level audit

| Column | Raw type | Final type | Missing before | Missing after | Unique before | Unique after |
|---|---|---|---:|---:|---:|---:|
| Name | str | string | 2 | 2 | 11562 | 11562 |
| Platform | str | string | 0 | 0 | 31 | 31 |
| Year_of_Release | float64 | Int64 | 269 | 269 | 39 | 39 |
| Genre | str | string | 2 | 2 | 12 | 12 |
| Publisher | str | string | 54 | 0 | 581 | 580 |
| NA_Sales | float64 | float64 | 0 | 0 | 402 | 402 |
| EU_Sales | float64 | float64 | 0 | 0 | 307 | 307 |
| JP_Sales | float64 | float64 | 0 | 0 | 244 | 244 |
| Other_Sales | float64 | float64 | 0 | 0 | 155 | 155 |
| Global_Sales | float64 | float64 | 0 | 0 | 629 | 629 |
| Critic_Score | float64 | float64 | 8582 | 8582 | 82 | 82 |
| Critic_Count | float64 | Int64 | 8582 | 8582 | 106 | 106 |
| User_Score | str | float64 | 6704 | 9129 | 96 | 95 |
| User_Count | float64 | Int64 | 9129 | 9129 | 888 | 888 |
| Developer | str | string | 6623 | 6623 | 1696 | 1696 |
| Rating | str | string | 6769 | 6769 | 8 | 8 |

### 10.3 Sales preservation

| Sales column | Raw total (millions) | Cleaned total (millions) |
|---|---:|---:|
| NA_Sales | 4,402.62 | 4,402.62 |
| EU_Sales | 2,424.67 | 2,424.67 |
| JP_Sales | 1,297.43 | 1,297.43 |
| Other_Sales | 791.34 | 791.34 |
| Global_Sales | 8,920.30 | 8,920.30 |

### 10.4 Final validation

All 16 notebook assertions passed:

| Check | Result |
|---|---|
| Raw reload content unchanged | Passed |
| Dataset dimensions preserved | Passed |
| Column order and index preserved | Passed |
| Expected data types | Passed |
| Expected missing-value positions | Passed |
| No exact duplicates | Passed |
| No missing sales | Passed |
| All sales values preserved | Passed |
| Nonnegative sales | Passed |
| Valid critic scores | Passed |
| Valid user scores | Passed |
| Nonnegative review counts | Passed |
| Positive available release years | Passed |
| Regional consistency within tolerance | Passed |
| Text whitespace removed | Passed |
| Unavailable publishers standardized | Passed |

## 11. Data Preservation and Reproducibility

**Raw dataset:** `data/raw/Video_Games_Sales_as_at_22_Dec_2016.csv`

**Processed dataset:** `data/processed/cleaned_video_games.csv`

**Cleaning notebook:** `notebooks/02_data_cleaning.ipynb`

The existing processed filename was retained in accordance with the Partner Revision Guide to maintain downstream compatibility. The CSV was exported without an index and reloaded using the expected data types. Frame comparison passed. The raw file remained unchanged during export.

Two independent kernel restarts and full notebook executions reproduced the baseline output.

| Verification | Baseline | Run 1 | Run 2 |
|---|---|---|---|
| Shape | 16,719 × 16 | Matched | Matched |
| Missing cells | 49,087 | Matched | Matched |
| Exact duplicates | 0 | Matched | Matched |
| Global sales (millions) | 8,920.30 | Matched | Matched |
| Raw SHA-256 | Recorded | Matched | Matched |
| Export SHA-256 | Recorded | Matched | Matched |
| Export verification | Passed | Passed | Passed |

**Raw SHA-256:**

`4ad802a9e51792e7a96b84da4501e5f64c97484d937ede9441d2e1145c1d7b03`

**Export SHA-256:**

`96d3d9d9f22847068425296b8b1b3d7bbb0e93eda623d8cba36617c8a3532c10`

Both CSV files must remain local and ignored by Git. Tracking status must be checked before submitting the cleaning PR.

## 12. Conclusion

The implemented cleaning strategy preserves all records, columns and sales values while standardizing data types, text and documented placeholders. All 16 integrity checks and both independent reproducibility tests passed.

Remaining limitations include four unresolved candidate identity records, four post-2016 release-year records, 269 missing release years and substantial rating and review-count missingness. These issues must be acknowledged in downstream analyses. Missing years must be excluded from year-based charts, and unverified post-snapshot years must be handled transparently.

Global numerical mean or median imputation was not performed. Mean imputation could compress rating variance and distort correlations. Any learned imputation or encoding must be fitted on training data only. Regional sales must not be used to predict global sales because they are components of the target. Post-release ratings are not valid predictors for a pre-release model. The model owner must regenerate the revised dataset and retrain and evaluate the model using the approved feature and eligibility rules.

The cleaned dataset is ready for partner review. EDA revision should begin after the cleaning PR is approved and merged.
