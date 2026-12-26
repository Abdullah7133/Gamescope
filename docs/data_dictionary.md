# GameScope — Data Dictionary



## Dataset Overview



- Dataset: Video Game Sales with Ratings

- Source: Kaggle — Video Game Sales with Ratings

- Original sales data source: VGChartz, scraped by Gregory Smith.

- Additional ratings and review data source: Metacritic.

- Content rating system: ESRB.

- Dataset URL: https://www.kaggle.com/datasets/rush4ratio/video-game-sales-with-ratings

- Raw records: 16,719

- Total columns: 16

- Unit of observation: A recorded video game release on a particular platform.

- Candidate record identifier: Name + Platform + Year_of_Release



## Column Definitions and Observed Data Profile



| Column | Meaning | Raw data type | Observed range / categories | Missing values | Unit / Expected domain |

|---|---|---|---|---:|---|

| Name | Video game title | str | 11,562 unique titles | 2 | Text |

| Platform | Gaming platform | str | 31 categories | 0 | Platform label |

| Year_of_Release | Game release year | float64 | 1980–2020 | 269 | Integer calendar year |

| Genre | Game genre | str | 12 categories | 2 | Genre label |

| Publisher | Publishing company | str | 581 categories | 54 | Company name |

| NA_Sales | North American sales | float64 | 0–41.36 | 0 | Millions of units, nonnegative |

| EU_Sales | European sales | float64 | 0–28.96 | 0 | Millions of units, nonnegative |

| JP_Sales | Japanese sales | float64 | 0–10.22 | 0 | Millions of units, nonnegative |

| Other_Sales | Sales in other regions | float64 | 0–10.57 | 0 | Millions of units, nonnegative |

| Global_Sales | Worldwide sales | float64 | 0.01–82.53 | 0 | Millions of units, nonnegative |

| Critic_Score | Critics' review score | float64 | 13–98 | 8,582 | Score from 0–100 |

| Critic_Count | Number of critic reviews | float64 | 3–113 | 8,582 | Nonnegative integer |

| User_Score | Users' review score | str | 96 distinct non-null raw values; numeric range 0–9.7 | 6,704 | Numeric score from 0–10 after conversion |

| User_Count | Number of user reviews | float64 | 4–10,665 | 9,129 | Nonnegative integer |

| Developer | Game development company | str | 1,696 categories | 6,623 | Company name |

| Rating | ESRB content rating | str | 8 categories | 6,769 | Content rating label |



## Additional Data Quality Observations



- User_Score contains 2,425 occurrences of the placeholder "tbd", which are not included in the original null count.

- Year_of_Release is stored as float64 and should be evaluated for conversion to a nullable integer type.

- Critic_Count and User_Count represent counts but are currently stored as floating-point values.

- The observed release-year range extends to 2020. Records after 2016 require further investigation.

- Observed ranges describe the current dataset and do not necessarily represent the full valid domain.

- After numeric conversion, User_Score ranges from 0 to 9.7.

- A total of 9,129 user scores are unavailable, including 2,425 TBD placeholders.

- No negative or fractional review counts were detected.

- Extra whitespace was detected in 29 game names and 2 publisher values.

- 188 publisher labels occur only once.

- Additional variable definitions and original data sources have been verified. Sales units and exact collection date require further source confirmation.



## Record Identity Findings



- The initial repeated-name check flagged 7,963 rows, including two records with missing names.

- Excluding missing names, 7,961 rows contain repeated game titles.

- A total of 2,806 distinct non-null game titles are repeated.

- 2,806 distinct game titles are repeated.

- Two records have missing game names.

- Four records share two repeated composite identity combinations.

- Madden NFL 13 has two records with identical candidate identifiers but different sales values.

- Repeated identifiers require investigation before duplicate removal.



## Machine Learning Considerations



Global_Sales is the proposed prediction target.



Regional sales must not be used as prediction inputs because they reveal information about global sales.



Post-release review scores and review counts must also be excluded from a pre-release prediction model.



## Dataset Limitations



- Some records have missing identity fields.

- Review scores are not available for every game.

- Historical sales may not represent current market conditions.

- Regional and global sales may differ slightly because of rounding.

- Repeated identifiers do not necessarily indicate duplicate records.

- Additional variable definitions and original data sources have been verified. Sales units and exact collection date require further source confirmation.





## Original Dataset Documentation Verification



The Kaggle dataset documentation confirms that

the dataset extends Gregory Smith's VGChartz

sales data with additional information scraped

from Metacritic.



### Verified Variable Definitions



- Critic_Score: Aggregate score compiled by

&#x20; Metacritic staff.

- Critic_Count: Number of critics contributing

&#x20; to the critic score.

- User_Score: Score given by Metacritic subscribers.

- User_Count: Number of users contributing

&#x20; to the user score.

- Developer: Party responsible for creating the game.

- Rating: ESRB content rating classification.



### Documented Dataset Limitations



Metacritic covers only a subset of gaming

platforms. Some games also lack observations

for individual additional variables.



The original documentation reports approximately

6,900 complete cases.



This limitation supports the observed missingness

patterns and the decision to retain records with

unavailable ratings for general sales analysis.



### Verification Scope



The original data sources and additional variable

definitions have been verified against the Kaggle

dataset description.



Sales measurement units, exact collection date,

and theoretical score ranges are not explicitly

confirmed in the supplied description.



Observed numerical ranges were independently

examined during data inspection.



### References



- Kaggle:

&#x20; https://www.kaggle.com/datasets/rush4ratio/video-game-sales-with-ratings



- Original dataset author:

&#x20; https://www.kaggle.com/gregorut/datasets



- VGChartz:

&#x20; https://www.vgchartz.com/



- Metacritic:

&#x20; https://www.metacritic.com/



- ESRB:

&#x20; https://www.esrb.org/
