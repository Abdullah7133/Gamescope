# GameScope — Data Cleaning Plan



## 1. Overview



**Project:** GameScope — Video Game Market Intelligence

**Dataset:** Video Game Sales with Ratings

**Raw records:** 16,719

**Original columns:** 16

**Stage:** Data Inspection Revision

**Status:** Proposed — Pending Review and Implementation



This document defines the proposed data cleaning strategy based on evidence collected in `01_data_inspection.ipynb`.



The objective is to improve data quality while preserving legitimate observations, maintaining dataset coverage and minimizing unnecessary information loss.



No permanent cleaning operations have been performed during this inspection stage.



## 2. Cleaning Objectives



- Preserve the original raw dataset.

- Standardize inconsistent data types and text placeholders.

- Investigate potential duplicate records.

- Handle missing information appropriately.

- Validate numerical ranges.

- Preserve legitimate high-selling games.

- Minimize potential selection bias.

- Maintain reproducibility and transparency.



## 3. Proposed Cleaning Decision Table



| Data Quality Issue | Affected Records | Proposed Action | Rationale | Potential Downside |

|---|---:|---|---|---|

| Missing game names | 2 | Investigate incomplete identities before deciding whether to remove | Game names are important for record identification | Removal may discard valid sales information |

| Repeated complete candidate identity | 2 | Investigate conflicting sales values before deletion | Matching name, platform and year does not prove duplication | Unresolved duplicates may influence totals |

| Missing release years | 269 | Retain records and exclude from year-based analysis | Preserves useful sales information | Historical analyses will contain fewer records |

| Release years after 2016 | 4 | Flag and investigate | May represent scheduled releases or metadata inconsistencies | Unverified years may distort temporal analysis |

| TBD user scores | 2,425 | Convert nonnumeric placeholders to NaN | Enables numerical score analysis | Original placeholder meaning must be documented |

| Missing user scores | 6,704 | Retain as missing | Avoids inventing ratings | Rating-based sample sizes are reduced |

| Total unavailable user scores | 9,129 | Use available-score subsets where required | Prevents unnecessary loss of sales records | Rating coverage remains unequal |

| Missing critic scores | 8,582 | Retain as missing | Avoids unnecessary deletion or imputation | Critic-based analyses have reduced coverage |

| Missing critic counts | 8,582 | Retain as missing | Missing review counts do not represent zero reviews | Limits review-count analysis |

| Missing user counts | 9,129 | Retain as missing | Preserves the distinction between zero and unavailable counts | Limits user engagement analysis |

| Missing publishers | 54 | Standardize unavailable publisher information | Supports consistent categorical handling | Publisher-specific information remains unavailable |

| Unknown publishers | 201 | Treat as unavailable publisher information | Unknown is a placeholder rather than an identified publisher | Reduces publisher-specific analytical coverage |

| Missing genres | 2 | Retain unless removal is justified; exclude from genre-specific analysis | Preserves other available information | Genre-based sample sizes may differ |

| Missing developers | 6,623 | Retain as missing or use an explicit unavailable category where appropriate | Avoids inventing developer information | Developer comparisons have incomplete coverage |

| Missing age ratings | 6,769 | Retain as missing | Missing age ratings do not indicate a particular classification | Limits age-rating analysis |

| Negative sales values | 0 | Validate nonnegative sales | Sales must not be negative | No current records require removal |

| Invalid critic scores | 0 | Validate the 0–100 range | Ensures numerical consistency | No current records require removal |

| Invalid numeric user scores | 0 | Validate the 0–10 range | Ensures numerical consistency | No current records require removal |

| Potential global sales outliers | 1,892 | Retain unless confirmed erroneous | High sales may represent legitimate blockbuster games | Extreme values influence means and model performance |

| Extra whitespace in Name | 29 | Strip leading and trailing whitespace | Improves record identity consistency | May reveal additional candidate duplicates |

| Extra whitespace in Publisher | 2 | Strip leading and trailing whitespace | Improves publisher grouping | Category counts may change |

| Rare publisher labels | 188 distinct labels | Retain legitimate labels | Preserves market coverage | Small samples limit comparisons |

| Uncommon rating categories | 15 | Investigate and retain legitimate labels | Preserves historical classifications | Small samples limit comparisons |



Affected record counts may overlap and must not be added together to estimate total affected rows.



## 4. Record Identity and Duplicate Handling



The proposed candidate record identity consists of:



- Name

- Platform

- Year_of_Release



Repeated game names alone do not establish duplication because the same game may be released on multiple platforms.



Two records share a complete candidate identity for Madden NFL 13 on PS3 in 2012 but contain conflicting sales values.



Two additional records share an incomplete candidate identity because their game names are missing.



These records require further investigation. No duplicate removal is currently justified solely by matching candidate identity fields.



Only confirmed duplicate records should be removed during the cleaning stage.



After standardizing text whitespace, candidate record identities should be checked again because formatting differences may conceal additional repeated identifiers.



## 5. Missing Rating Strategy Comparison



| Strategy | Remaining Records | Removed Records | Retained Percentage |

|---|---:|---:|---:|

| Retain all records | 16,719 | 0 | 100.00% |

| Keep available critic scores only | 8,137 | 8,582 | 48.67% |

| Keep available user scores only | 7,590 | 9,129 | 45.40% |

| Keep both scores available | 7,017 | 9,702 | 41.97% |



Requiring both critic and user scores would remove 58.03% of the original dataset.



This level of removal is not appropriate for general sales-based analysis because all five sales columns contain complete data.



### Proposed Strategy



Retain records with unavailable ratings for general analysis.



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



## 8. Proposed Data Type Standardization



| Column | Proposed Data Type |

|---|---|

| Name | String |

| Platform | String |

| Year_of_Release | Nullable integer (Int64) |

| Genre | String |

| Publisher | String |

| NA_Sales | Float |

| EU_Sales | Float |

| JP_Sales | Float |

| Other_Sales | Float |

| Global_Sales | Float |

| Critic_Score | Float |

| Critic_Count | Nullable integer (Int64) |

| User_Score | Float |

| User_Count | Nullable integer (Int64) |

| Developer | String |

| Rating | String |



Missing values must remain distinguishable from valid numerical zeros.



Text labels should be inspected and standardized without merging distinct legitimate categories.



## 9. Planned Regional Sales Consistency Check



During the cleaning revision stage, the sum of regional sales will be compared with reported global sales.



The regional columns are:



- NA_Sales

- EU_Sales

- JP_Sales

- Other_Sales



Differences will be investigated using an appropriate tolerance justified by the dataset's numerical precision.



Reported global sales must not be silently replaced with calculated regional totals.



## 10. Planned Cleaning Validation



After implementing the approved cleaning strategy, the following checks will be performed:



- Before-and-after record counts.

- Missing value comparison.

- Data type comparison.

- Confirmed duplicate checks.

- Numerical range validation.

- Category count comparison.

- Regional and global sales consistency checks.

- Sales total comparison.

- Reproducibility checks.

- Validation assertions.



## 11. Data Preservation and Reproducibility



The original raw dataset will remain unchanged.



**Raw dataset path:**



`data/raw/Video_Games_Sales_as_at_22_Dec_2016.csv`



**Planned processed dataset path:**



`data/processed/cleaned_video_games.csv`



Cleaning operations will be implemented in `notebooks/02_data_cleaning.ipynb` after approval of the inspection revision.



## 12. Conclusion



The proposed cleaning strategy prioritizes data integrity, analytical usefulness and transparency.



Missing values, unusual release years and extreme sales require evidence-based decisions rather than automatic deletion.



This document is a proposed cleaning plan and will be updated with actual implementation results during the cleaning revision stage.
