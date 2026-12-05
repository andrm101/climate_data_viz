# Climate VIS Project – Research Question Options

As of 2026-12-05

> **Decision (2026-12-05): Option A, "Do trends and extremes cluster alike?"**
> Member 1 owns R1 (Trends). The shared data basis is built (`Gold_Shared.ipynb`), and so are the R1 gold table and dashboard. R2 and R3 are skeletons for their owners. See [WALKTHROUGH.md](WALKTHROUGH.md) for how the pieces fit together.

## Shared basis for every option

All four options use the same scope, data preparation and team roles, so the three requirements feed one linked dashboard.

- **Scope:** European cities as Berkeley Earth grid cells, 1900–2013, with drill-down from country to grid cell.
- **Data preparation:** one shared table of monthly anomalies against the 1951–1980 normal for the same calendar month and cell; deduplicated on `grid_id`.
- **Target users:** science journalists and climate communicators who explain climate change to the public.
- **Linking:** one map and one shared time brush; selecting a period, cell or cluster in any view updates all others.

| Role | Focus | Contribution in every option |
| --- | --- | --- |
| Member 1 | Trends | Pace of warming since 1900 by place and season; clusters places that warm alike |
| Member 2 | Extremes | Detects extreme warm and cold months (anomalies); clusters places by their extreme profile |
| Member 3 | Context angle | A third angle that changes per option (geography, reliability, seasonal cycle or global context) |

## Option A – Do trends and extremes cluster alike? ✅ chosen

**Research question:** How has warming since 1900 changed both typical and extreme temperatures across European cities, and do places that warm in similar ways also show similar changes in extremes?

| Req | Owner | Requirement (user task) | Views |
| --- | --- | --- | --- |
| R1 | Member 1 | The user can compare how fast places have warmed since 1900, by season, and see which places warmed in similar ways. | Trend timeline per place and season; map of trend clusters |
| R2 | Member 2 | The user can see how often extreme warm and cold months occur over time, where they occur, and which places share a similar extreme profile. | Timeline of extreme counts with time brush; map of extreme clusters; detail view of one cell's anomalies |
| R3 | Member 3 | The user can check whether the trend and extreme clusters follow geography: north vs. south (latitude) and west vs. east (Atlantic vs. continental). | Latitude/longitude vs. trend and extremes scatter; map with clusters over geography |

**Storyline:** Europe is warming (R1) → extremes shift too (R2) → the two cluster maps agree or differ (R1 + R2) → geography explains why (R3) → drill down to one place.

**Note:** distance to the coast is not in the data and would need an extra dataset.

## Option B – Does the trend explain the extremes?

**Research question:** Is the increase in extreme months across Europe since 1900 explained by the steady warming trend, or do some places show more extremes than their warming alone would predict?

| Req | Owner | Requirement (user task) | Views |
| --- | --- | --- | --- |
| R1 | Member 1 | The user can compare how fast places have warmed since 1900, by season, and see which places warmed in similar ways. | Trend timeline per place and season; map of trend clusters |
| R2 | Member 2 | The user can find places with more extreme months than their warming trend predicts, and see which places share that pattern. | Scatter of warming trend vs. change in extreme frequency; map of clusters of "excess" extremes; detail view of one cell's anomalies |
| R3 | Member 3 | The user can see how certain each trend and extreme is (measurement uncertainty, months reported) and hide unreliable places. | Uncertainty bands on timelines; map of data quality per cell; "reliable cells only" filter for all views |

**Storyline:** Europe is warming (R1) → extremes rise with it (R2) → but some places have more extremes than expected (R2) → are they real or noise? (R3) → drill down to one place.

**Note:** R2 needs extremes measured on detrended anomalies, which is more statistics work than in the other options.

## Option C – Seasons

**Research question:** In which seasons and places has warming in Europe since 1900 been fastest, and do the same seasons and places show the largest increase in extreme months?

| Req | Owner | Requirement (user task) | Views |
| --- | --- | --- | --- |
| R1 | Member 1 | The user can compare the pace of warming per season and place since 1900, and see which places warmed in similar ways. | Season × decade heatmap of trends; map of trend clusters |
| R2 | Member 2 | The user can see in which seasons and places extreme months have increased most, and which places share a seasonal extreme profile. | Season × decade heatmap of extreme counts; map of extreme clusters; detail view of one cell's anomalies |
| R3 | Member 3 | The user can see whether the gap between summer and winter temperatures is growing or shrinking, and where. | Yearly cycle per decade (line or circular chart); map of change in the summer–winter gap |

**Storyline:** warming differs by season (R1) → so do extremes (R2) → together they change the shape of the year (R3) → drill down to one place.

**Note:** season becomes the main dimension in every view, so the shared heatmap layout keeps R1 and R2 directly comparable.

## Option D – Framed for the users

**Research question:** Where in Europe has climate change since 1900 been felt most strongly: through steady warming, through more frequent extremes, or both?

| Req | Owner | Requirement (user task) | Views |
| --- | --- | --- | --- |
| R1 | Member 1 | The user can compare how fast places have warmed since 1900, by season, and see which places warmed in similar ways. | Trend timeline per place and season; map of trend clusters |
| R2 | Member 2 | The user can see how often extreme warm and cold months occur over time, where they occur, and which places share a similar extreme profile. | Timeline of extreme counts with time brush; map of extreme clusters; detail view of one cell's anomalies |
| R3 | Member 3 | The user can compare a place, country or cluster with Europe as a whole, the other continents and the global average, and rank places by how much they changed. | Comparison timeline (place vs. Europe vs. world); sortable ranking list linked to the map |

**Storyline:** Europe vs. the world (R3) → how fast places warm (R1) → where extremes rise (R2) → how a chosen place compares (R3).

**Note:** the same content as Option A, worded for journalists; easier to tell as a story but less precise as a research question.

## Comparison and recommendation

Option B with the reliability requirement is the strongest analytically; Option A with geography is the most balanced between the three members.

| Option | Third angle (R3) | Strength | Effort |
| --- | --- | --- | --- |
| A | Geography | Balanced: each member answers one sub-question (how fast, how extreme, why there) | Medium |
| B | Reliability | Sharpest finding; R3 also covers the accessibility point (explaining uncertainty) | Higher (detrending) |
| C | Seasonal cycle | Fresh angle; builds on the seasonal part of R1 | Medium |
| D | Global context | Easiest to tell as a story for journalists | Low to medium |

All four options can also include B's trend vs. extremes scatter as one view.
