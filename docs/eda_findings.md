\# GameScope — Exploratory Data Analysis Findings



\## 1. Introduction



This document summarizes the major findings from the exploratory data analysis conducted for the GameScope — Video Game Market Intelligence project.



The objective is to understand historical video game sales patterns and provide evidence for market intelligence, dashboard development and predictive modeling.



\## 2. Dataset Overview



| Metric | Value |

|---|---:|

| Total Records | 16,719 |

| Total Columns | 16 |

| Unique Game Titles | 11,562 |

| Unique Platforms | 31 |

| Unique Genres | 12 |

| Identified Publishers | 579 |

| Missing Values | 49,087 |

| Exact Duplicates | 0 |

| Total Global Sales (Millions) | 8,920.30 |



\*\*Data source:\*\* \[Video Game Sales with Ratings — Kaggle](https://www.kaggle.com/datasets/rush4ratio/video-game-sales-with-ratings)



\*\*Analytical input:\*\* `data/processed/cleaned\_video\_games.csv`



Sales figures are expressed in millions of units. Records represent game-platform observations rather than exclusively unique game titles.



\---



\## 3. Key Analytical Findings



\### 3.1 Global Sales Are Highly Right-Skewed



\*\*Evidence:\*\*



| Metric | Value |

|---|---:|

| Mean Sales | 0.534 million |

| Median Sales | 0.170 million |

| Maximum Sales | 82.53 million |

| Skewness | 17.378 |



Most records have relatively low sales, while a small number of blockbuster titles achieve exceptionally high sales.



\*\*Possible explanation:\*\* Successful franchises and widely adopted platforms may contribute to unusually high sales.



\*\*Chart references (E1):\*\*

\- Distribution of Global Video Game Sales

\- Global Sales Boxplot

\- Log-Transformed Global Sales Distribution



\*\*Limitation:\*\* Extreme observations influence the mean and make it less representative of typical sales.



\*\*Practical implication:\*\* Median sales should accompany mean sales in market comparisons. A log-transformed target may also be evaluated during predictive modeling.



\### 3.2 High Total Sales Do Not Always Indicate High Typical Sales



\*\*Evidence:\*\*



| Category | Records | Total Sales (Millions) | Median Sales (Millions) |

|---|---:|---:|---:|

| Action | 3,370 | 1,745.27 | 0.190 |

| Sports | 2,348 | 1,332.00 | 0.220 |

| Shooter | 1,323 | 1,052.94 | 0.230 |

| Platform | 888 | 828.08 | 0.270 |



Action leads total genre sales, while Platform games have the highest median sales among genres.



PS2 leads total platform sales with 1,255.64 million. However, NES has a higher median of 1.375 million based on 98 records.



Nintendo leads publisher sales with 1,788.81 million across 706 records.



\*\*Possible explanation:\*\* Aggregate sales reflect both the number of recorded releases and their individual commercial performance.



\*\*Chart references (E2):\*\*

\- Total Global Sales by Genre

\- Top 10 Platforms by Global Sales

\- Top 10 Publishers by Global Sales



\*\*Limitation:\*\* Categories differ in sample size, historical coverage and exposure to blockbuster titles. Publisher rankings exclude 255 records with unknown publishers.



\*\*Practical implication:\*\* Market opportunities should be evaluated using total sales, median sales and record counts together.



\### 3.3 Regional Markets Exhibit Different Genre Preferences



\*\*Evidence:\*\*



| Region | Total Sales (Millions) | Regional Sales Share |

|---|---:|---:|

| North America | 4,402.62 | 49.38% |

| Europe | 2,424.67 | 27.19% |

| Japan | 1,297.43 | 14.55% |

| Other | 791.34 | 8.88% |



North America is the largest recorded regional market.



| Region | Leading Genre | Within-Region Genre Share |

|---|---|---:|

| North America | Action | 19.97% |

| Europe | Action | 21.42% |

| Japan | Role-Playing | 27.40% |

| Other | Action | 23.33% |



Role-Playing represents 27.40% of Japanese sales among records with known genres, compared with 7.52% in North America.



\*\*Possible explanation:\*\* Regional differences may reflect audience preferences, platform availability and local publishing strategies.



\*\*Chart references (E3):\*\*

\- Total Sales by Region

\- Genre Sales Across Regions

\- Regional Genre Preferences (%)



\*\*Limitation:\*\* These percentages describe historical recorded sales rather than current consumer preferences. Regional market shares use the sum of regional sales as their denominator, while genre shares use records with known genres.



\*\*Practical implication:\*\* Regional marketing and localization strategies should consider differences in observed genre demand.



\### 3.4 Critic Scores Have a Stronger Sales Association Than User Scores



\*\*Evidence:\*\*



| Relationship | Sample Size | Pearson | Spearman |

|---|---:|---:|---:|

| Critic Score vs Sales | 8,137 | 0.2455 | 0.3940 |

| User Score vs Sales | 7,590 | 0.0881 | 0.1501 |



Critic scores show a stronger positive association with global sales than user scores in their respective available-record subsets.



Critic score coverage is 48.67%, while user score coverage is 45.40%.



Records with available critic scores have median sales of 0.24 million, compared with 0.12 million for records without critic scores.



\*\*Possible explanation:\*\* Commercially successful or widely marketed games may receive greater review coverage.



\*\*Chart references (E4):\*\*

\- Critic Score vs. Global Sales

\- User Score vs. Global Sales



\*\*Limitation:\*\* Missing review information may introduce selection bias. The correlations use different subsets, and correlation does not establish causation.



\*\*Practical implication:\*\* Review scores provide useful post-release analytical information but should not be treated as guarantees of commercial success or used as unavailable pre-release predictors.



\### 3.5 Genre-Platform Combinations Reveal Different Market Opportunities



\*\*Evidence:\*\*



| Genre | Platform | Records | Total Sales (Millions) | Median Sales (Millions) |

|---|---|---:|---:|---:|

| Action | PS3 | 380 | 301.55 | 0.315 |

| Sports | Wii | 260 | 288.61 | 0.225 |

| Shooter | X360 | 203 | 276.98 | 0.390 |

| Shooter | XOne | 38 | 60.39 | 1.100 |

| Shooter | PS4 | 41 | 88.56 | 0.960 |



Action on PS3 leads total sales among observed genre-platform combinations.



Shooter on XOne has the highest median sales among combinations containing at least 30 records.



\*\*Possible explanation:\*\* Platform audiences and genre compatibility may influence historical sales performance.



\*\*Chart reference (E5):\*\*

\- Total Sales by Genre and Platform



\*\*Limitation:\*\* Of 293 observed combinations, 162 contain fewer than 30 records. The minimum threshold of 30 records is an exploratory screening rule, not a guarantee of statistical reliability.



\*\*Practical implication:\*\* Genre-platform opportunities should be evaluated using both sales performance and supporting sample sizes.



\### 3.6 Historical Sales Patterns Reflect Different Release Periods and Platform Lifecycles



\*\*Evidence:\*\*



| Release Year | Records | Total Sales (Millions) |

|---|---:|---:|

| 2007 | 1,197 | 605.37 |

| 2008 | 1,427 | 671.79 |

| 2009 | 1,426 | 658.88 |

| 2010 | 1,255 | 590.59 |

| 2016 | 502 | 130.10 |



The 2008 release cohort has the highest recorded release count and total sales.



PS2 reaches its highest release-cohort sales in 2004, PS3 in 2011 and PS4 in 2015 within the observed historical period.



\*\*Possible explanation:\*\* Console generations, release schedules and changing market conditions may contribute to these patterns.



\*\*Chart references (E6):\*\*

\- Recorded Game-Platform Releases by Year

\- Global Sales Grouped by Release Year

\- Historical Sales Trends of Top 5 Genres

\- Historical Platform Lifecycle Comparison



\*\*Limitation:\*\* Historical analysis uses 16,446 records, excluding 269 records with missing release years and four records dated after 2016. Recent releases may have had less time to accumulate sales.



Sales grouped by release year represent accumulated recorded sales of games released in that year, not necessarily sales transacted during that calendar year.



\*\*Practical implication:\*\* Platform lifecycle and release timing should be considered when evaluating historical market performance.



\### 3.7 Correlation Analysis Identifies Important Relationships and Leakage Risks



\*\*Evidence:\*\*



| Variable Pair | Pearson | Spearman |

|---|---:|---:|

| North American Sales and Global Sales | 0.94 | 0.79 |

| European Sales and Global Sales | 0.90 | 0.69 |

| Japanese Sales and Global Sales | 0.61 | 0.15 |

| Critic Score and User Score | 0.58 | 0.54 |

| Critic Count and Global Sales | 0.30 | 0.41 |



Regional sales exhibit strong relationships with global sales because global sales approximately equal the sum of regional sales.



\*\*Possible explanation:\*\* Differences between Pearson and Spearman correlations may reflect skewness, extreme observations and nonlinear relationships.



\*\*Chart references (E7):\*\*

\- Pearson Correlation Matrix

\- Spearman Correlation Matrix



\*\*Limitation:\*\* Pairwise sample sizes vary. Sales-to-sales comparisons use 16,719 records, while critic-to-user score comparisons use 7,017 records.



\*\*Practical implication:\*\* Regional sales must be excluded from global sales prediction to prevent target leakage. Correlation strength alone should not determine feature selection.



\### 3.8 Recorded Publisher Sales Are Highly Concentrated



\*\*Research question:\*\* Are global video game sales concentrated among a small number of leading publishers?



\*\*Hypothesis:\*\* The top 10 identified publishers account for more than 50% of global sales attributed to identified publishers.



\*\*Method:\*\* Publishers were ranked by total global sales. Individual and cumulative sales shares were calculated after excluding unknown publisher records.



\*\*Evidence:\*\*



| Publisher Group | Combined Sales Share |

|---|---:|

| Top 5 Publishers | 53.15% |

| Top 10 Publishers | 70.62% |

| Top 20 Publishers | 85.94% |

| Remaining 559 Publishers | 14.06% |



The analysis covers 579 identified publishers with combined sales of 8,871.09 million.



Nintendo individually accounts for 20.16% of identified publisher sales.



\*\*Hypothesis evaluation:\*\* The hypothesis is supported by the observed data. The top 10 publishers exceed the proposed 50% threshold by 20.62 percentage points.



\*\*Possible explanation:\*\* Established publishers may benefit from recognizable franchises, larger portfolios and wider distribution networks.



\*\*Chart reference (E8):\*\*

\- Publisher Market Concentration



\*\*Limitation:\*\* Unknown publishers are excluded. Historical publisher labels may not reflect current corporate ownership. This is a descriptive evaluation rather than a formal statistical significance test.



\*\*Practical implication:\*\* Publisher concentration supports competitive benchmarking, publisher selection and investigation of specialized market segments.



\---



\## 4. Machine Learning Considerations



The following considerations should guide the predictive modeling stage:



| Analytical Observation | Modeling Consideration |

|---|---|

| Highly skewed sales distribution | Evaluate original and log-transformed targets. |

| Valid blockbuster observations | Retain them and assess their influence on prediction errors. |

| Categorical market differences | Investigate genre, platform and publisher features. |

| Missing feature values | Apply appropriate missing-value handling within the training pipeline. |

| Regional and global sales relationships | Exclude regional sales to prevent target leakage. |

| Post-release review information | Exclude review scores and counts from pre-release prediction. |

| Historical market changes | Consider temporal generalization during model evaluation. |



All learned preprocessing operations must be fitted using training data only.



These considerations are modeling recommendations rather than experimentally validated model results.



\## 5. Overall Limitations



\- The dataset represents a historical snapshot rather than the current video game market.

\- Records represent game-platform observations rather than exclusively unique titles.

\- Missing ratings and review counts may introduce selection bias.

\- Historical release cohorts have unequal sales accumulation periods.

\- Small category combinations may produce unstable performance estimates.

\- Blockbuster titles influence aggregate sales and mean values.

\- Unresolved identity and release-year anomalies remain documented in the cleaning stage.

\- Observed associations do not establish causal relationships.

\- Sales volumes do not directly measure revenue or profitability.



\## 6. Conclusion



The exploratory data analysis identifies substantial historical differences in video game sales across genres, platforms, publishers, regions and release periods.



The findings highlight the importance of robust descriptive statistics, regional comparisons, sample-size awareness and responsible interpretation.



This analysis provides an evidence-based foundation for the GameScope dashboard, knowledge base and predictive modeling components.



Final notebook reproducibility and dataset integrity checks must be completed before submission and partner review.

