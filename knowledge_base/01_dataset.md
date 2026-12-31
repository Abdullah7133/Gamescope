# Video Game Sales with Ratings — dataset documentation
Source: https://www.kaggle.com/datasets/rush4ratio/video-game-sales-with-ratings

This historical dataset combines VGChartz video game sales observations with Metacritic review information. Each observation describes a game on a platform. Genre, publisher, release year and platform support comparisons of historical releases. Regional and global sales measure units in millions, not monetary revenue. The additional review columns cover only a subset of games and platforms; absence of reviews is not a score of zero.

GameScope uses a late-2016 dataset snapshot. Grouping reported global sales by release year shows the observed sales of games released in each year, not total sales transacted during each calendar year. Recent releases had less time to accumulate recorded sales. The data does not represent the present market, all digital sales, or a uniform lifetime-sales horizon.

To calculate dataset-wide counts, rankings or totals, use GameScope's analytics endpoints with the desired filters. Do not calculate totals by combining global sales with regional columns; those are overlapping measures of sales. Read the cleaning report and data dictionary for project-specific data-quality decisions.
