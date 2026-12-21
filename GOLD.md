# Gold data – Changelog

**Source:** the cleaned tables in `Data/clean/` (see [CLEANING.md](CLEANING.md)).
**Code:**
- [`Gold_Shared.ipynb`](Gold_Shared.ipynb): the shared basis.
- [`Gold_R1_Trends.ipynb`](Gold_R1_Trends.ipynb): R1.
- [`Gold_R2_Extremes.ipynb`](Gold_R2_Extremes.ipynb): R2.
- [`Gold_R3_Geography.ipynb`](Gold_R3_Geography.ipynb): R3.

**Output:** `Data/gold/` (UTF-8 CSV, committed: the dashboards run straight after cloning).
**Research question (Option A):** see [RESEARCH_QUESTIONS.md](RESEARCH_QUESTIONS.md).

Each gold notebook writes every step as **Finding/Decision → Why → code**, ending with checks (`assert`) that stop the notebook before it saves bad data.

## Result at a glance

| Table | Built by | Rows | One row per | Status |
|---|---|---:|---|---|
| `cells.csv` | Gold_Shared | 211 | grid cell | done |
| `monthly.csv` | Gold_Shared | 287,804 | grid cell × month (Jan 1900 – Aug 2013) | done |
| `r1_seasonal.csv` | Gold_R1_Trends | 71,740 | grid cell × year × season | done |
| `r1_trends.csv` | Gold_R1_Trends | 211 | grid cell | done |
| `r2_extremes.csv` | Gold_R2_Extremes | 24,054 | grid cell × year | done |
| `r2_profiles.csv` | Gold_R2_Extremes | 211 | grid cell | done |
| `r3_geography.csv` | Gold_R3_Geography | 211 | grid cell | done |
| `r3_normals.csv` | Gold_R3_Geography | 2,532 | grid cell × calendar month | done (no longer shown in a dashboard) |

## Shared basis (`Gold_Shared.ipynb`)

### 1. Selected Europe from 1900
- **Decision:**
  - keep 38 European countries, inside 34–72° N and 25° W–45° E;
  - keep data from January 1900 to the end of the data (August 2013).
- **Why:**
  - The box removes Siberia and the Urals (78 Russian cities) and 2 Spanish island cities.
  - Before 1900 the uncertainty is ±1–4 °C (`CLEANING.md`, "Deliberately not changed").

### 2. One row per grid cell (deduplicated on `grid_id`)
- **Finding:** the 581 European city locations (580 distinct names) sit in only 211 grid cells. Cities in one cell have identical values (`CLEANING.md`, step 7).
- **Decision:** the unit of analysis is the grid cell.
  - City names are kept as a label: up to 3 names, then "+N".
  - A cell that spans a border takes its most common country.
- **Why:** counting each city would give densely listed areas (such as the Ruhr, with 20 cities in one cell) extra weight in every average and cluster.

### 3. Monthly anomaly against the 1951–80 normal
- **Decision:**

  > anomaly = temperature − the cell's 1951–1980 mean for the **same calendar month**

- **Why:** raw temperatures differ by about 20 °C between places and by up to 30 °C between seasons, while warming is about 1 °C. The anomaly removes both, so places and months compare on *change*. 1951–1980 is Berkeley Earth's own reference period.
- **Check:** every cell has a full 12-month normal and all 1,364 months.

### Tables

**`cells.csv`** has one row per grid cell, with these columns:
- `grid_id` (key, same as in `Data/clean`);
- `name` (up to 3 city names);
- `n_cities`;
- `country`;
- `lat` and `lon` (grid-cell centre).

**`monthly.csv`** has one row per grid cell × month, with these columns:
- `grid_id`, `year`, `month`;
- `temp` (°C);
- `uncertainty` (°C, Berkeley Earth's 95% range);
- `anomaly` (°C, compared with the 1951–80 normal for that cell and calendar month).

## R1 – Trends (`Gold_R1_Trends.ipynb`, Member 1)

### 1. Years and seasons from monthly anomalies
- **Decision:**
  - `annual` is the mean of the 12 monthly anomalies.
  - `winter` is December of the previous year plus January and February.
  - `summer` is June to August.
  - A year or season counts only if **all** its months exist.
- **Result:**
  - Annual values run 1900–2012, because 2013 ends in August.
  - Summer runs 1900–2013.
  - Winter runs 1901–2013, because winter 1900 would need December 1899.
- **Why:** standard meteorological seasons. A half-measured year would look falsely warm or cold.

### 2. Warming rate per cell and season
- **Decision:** the warming rate is the slope of a least-squares straight line of anomaly on year, × 10, in **°C per decade**.
  - `rate_annual`, `rate_winter`, `rate_summer`: since 1900.
  - `rate_annual_1950`: since 1950, to show whether warming sped up.
- **Why:** the unit used in IPCC and EEA reports, so journalists can compare our numbers with the ones they quote.
- **Result:** the median rate since 1900 is +0.11 °C/decade (range +0.06 to +0.18). Since 1950 it is +0.21.

### 3. Trend clusters: places that warmed alike
- **Decision:** k-means on each cell's 11 decade-average annual anomalies (1900s–2000s).
  - The 2010s are left out because they hold only 3 years.
  - k is tried at 3, 4 and 5, and the best silhouette wins.
  - No scaling, because all inputs share the unit °C.
  - Clusters are named **T1** (least warming in the 2000s) to **Tk**.
- **Why:** two places warm alike when their paths have the same shape. Decade means keep the shape and smooth out single odd years.
- **Result:** silhouette 0.392 for k=3, 0.337 for k=4 and 0.331 for k=5, so **k = 3**.

  | Cluster | Cells | Mostly | Rate annual | Winter | Summer | Since 1950 |
  |---|---:|---|---:|---:|---:|---:|
  | T1 | 95 | Spain, France, Italy | 0.105 | 0.085 | 0.135 | 0.196 |
  | T2 | 42 | Russia, Ukraine, Romania | 0.119 | 0.148 | 0.122 | 0.189 |
  | T3 | 74 | Russia, Poland, Germany | 0.114 | 0.108 | 0.107 | 0.239 |

  Rates are medians in °C/decade.

### Tables

**`r1_seasonal.csv`** has one row per grid cell × year × season. Columns: `grid_id`, `year`, `season` (`annual` / `winter` / `summer`) and `anomaly` (°C, the mean of the monthly anomalies).

**`r1_trends.csv`** has one row per grid cell. Columns: `grid_id`, `rate_annual`, `rate_winter`, `rate_summer`, `rate_annual_1950` (all in °C/decade) and `trend_cluster` (T1–T3).

## R2 – Extremes (`Gold_R2_Extremes.ipynb`, Member 2)

The notebook holds the full decisions; this is the summary the dashboards rely on. **Member 2: expand each point here in the same format as the other sections.**
- **Definition:** a month is *extreme warm* when it is warmer than the warmest 10 % of that place's same calendar month in 1951–80, and *extreme cold* when colder than the coldest 10 %. The baseline therefore gives 10 % of each by construction.
- **`r2_extremes.csv`:** one row per grid cell × year: `grid_id`, `year`, `months`, `warm`, `cold` (counts of extreme months).
- **`r2_profiles.csv`:** one row per grid cell: `warm_before`, `warm_after`, `cold_before`, `cold_after` (shares before 1951 and after 1980) and `extreme_cluster` (E1–E3, k-means).

## R3 – Geography (`Gold_R3_Geography.ipynb`, Member 3)

**Answer in short:**
- **Trend clusters (R1)** follow geography in both directions: north–south **and** west–east. Summer warming follows latitude; winter warming follows continentality.
- **Extreme clusters (R2)** follow mainly west–east. The rise in warm extremes was largest by the Atlantic, the opposite of the warming rate.
- **The two cluster maps agree in part** (Cramér's V = 0.56).

### 1. Geography measures
- **Decision:** three measures per cell:
  - `lat`, `lon`: from `cells.csv`, unchanged;
  - `continentality`: the **annual temperature range**, i.e. the warmest minus the coldest month of the cell's **1951–80 normal** (°C);
  - `normal_temp`: the mean of the 12 normals (°C), for context.
- **Why:**
  - West–east in climate terms means "how far the Atlantic's moderating influence reaches". The ocean damps the seasonal cycle, so the annual range is the textbook basis of continentality. Longitude alone puts places with very different climates in one column: Santander and Albacete lie 2° apart but have annual ranges of 8 °C and 19 °C.
  - Warmest minus coldest month, not July minus January, because some cells peak in August or bottom out in February.
  - 1951–80 is the anomalies' normal, so the measure does not include the warming it is meant to explain.
- **Rejected:**
  - **Conrad's continentality index** divides by sin(latitude), which builds north–south into the west–east measure.
  - **Distance to the coast** is not in the data.
- **Result:** the range runs from about 8 °C (Gijón, Santander, Brest, Belfast) to 32 °C (Volgograd, Kamyshin). It follows longitude closely (ρ = +0.88) but not latitude (ρ = +0.37), so it is a separate axis from north–south.

### 2. Geographic bands (segmentation)
- **Decision:** each measure is cut into three bands:

  | Measure | Bands | Cells per band |
  |---|---|---|
  | Latitude | South < 45° N · Centre 45–55° N · North ≥ 55° N | 66 · 104 · 41 |
  | Longitude | West < 5° E · Centre 5–20° E · East ≥ 20° E | 51 · 65 · 95 |
  | Continentality | Maritime < 16 °C · Transitional 16–22 °C · Continental ≥ 22 °C | 54 · 75 · 82 |

- **Why:** a band turns the answer into a sentence a journalist can quote ("49 of the 54 maritime places are T1"). Round limits, chosen close to the thirds of each measure so no band is tiny. The continuous measures stay in the table for the scatter plots.

### 3. Do the trend clusters follow geography?
- **Decision:** cross-tables of cluster × band, plus the effect size **η²** per measure (the share of its variation that lies between clusters; 0 = clusters fully mixed, 1 = each in its own strip), checked with a Kruskal–Wallis test.
- **Why:** η² gives one comparable number per direction, so "north–south vs. west–east" can be answered, not just shown. Kruskal–Wallis is rank-based. The p-values are optimistic, because neighbouring cells are correlated, so η² and the tables carry the argument.
- **Result:**

  | Measure | η² | Median T1 | Median T2 | Median T3 |
  |---|---:|---:|---:|---:|
  | Latitude | 0.52 | 44° N | 46° N | 54° N |
  | Longitude | 0.57 | 3° E | 33° E | 24° E |
  | Continentality | 0.52 | 16 °C | 25 °C | 24 °C |

  - Latitude separates T3 (north) from T1 and T2; continentality separates T1 (maritime) from T2 and T3. T1 and T2 share latitudes, which is why latitude alone could not tell them apart.
  - All 51 places west of 5° E are T1; 49 of the 54 maritime places are T1; 1 of the 82 continental places is.

### 4. Does the pace of warming follow geography?
- **Decision:** Spearman ρ between each measure and each R1 rate.
- **Why:** journalists will ask "does it warm faster in the north / in the east?". Spearman, because the relation need not be a straight line.
- **Result:**

  | Rate (°C/decade) | Latitude | Longitude | Continentality |
  |---|---:|---:|---:|
  | Annual since 1900 | +0.21 | +0.53 | +0.64 |
  | Winter since 1900 | +0.08 | +0.58 | **+0.68** |
  | Summer since 1900 | **−0.72** | +0.07 | −0.05 |
  | Annual since 1950 | +0.60 | +0.38 | +0.55 |

  Summer warming was fastest in the south; winter warming fastest inland. This matches R1's seasonal finding (T1 summer-led, T2 winter-led).

### 5. Extreme clusters (from R2) and agreement of the two cluster maps
- **Decision:** join Member 2's `r2_profiles.csv`: `extreme_cluster` (E1–E3) and the share of extreme warm and cold months before (1900–1950) and after (1981–2013) the baseline. Repeat step 3's checks for the extreme clusters; measure the agreement of trend and extreme clusters with **Cramér's V** (0 = unrelated, 1 = one map predicts the other).
- **Why:** R3 must test **both** cluster maps against geography, and the research question asks whether "places that warm in similar ways also show similar changes in extremes". Cramér's V does not assume that T1 should match E1. If `r2_profiles.csv` is missing, the column stays empty and the dashboards offer only the trend clusters.
- **Result, extreme clusters:**

  | Measure | η² | Median E1 | Median E2 | Median E3 |
  |---|---:|---:|---:|---:|
  | Latitude | 0.31 | 51° N | 51° N | 41° N |
  | Longitude | 0.67 | 31° E | 11° E | 0° E |
  | Continentality | 0.62 | 25 °C | 17 °C | 16 °C |

  - **West–east dominates:** 74 of the 82 continental places are E1; none of the 54 maritime places is. North–south only splits off the far south: 38 of the 39 E3 places lie south of 45° N.
- **Result, agreement:** Cramér's V = 0.56 (adjusted Rand index 0.25), a partial agreement:
  - T2 (continental south-east) is almost entirely E1 (41 of 42);
  - T1 (maritime west and south) is almost entirely E2 or E3 (90 of 95);
  - T3 (north-east) splits between E1 (40) and E2 (34): there, places that warmed alike did **not** change alike in extremes.
- **Result, extremes against the warming rate:** the rise in warm-extreme months is largest by the Atlantic and smallest inland (Spearman ρ = −0.68 with continentality), although inland places warmed *faster* (step 4: ρ = +0.64). Local percentile thresholds may contribute to this pattern, but annual range measures seasonality and the correlations do not establish a cause. Cold extremes fell everywhere, with little geographic pattern (|ρ| ≤ 0.37).

### Tables

**`r3_geography.csv`** has one row per grid cell. Columns: `grid_id`, `continentality`, `normal_temp` (°C), `lat_band`, `lon_band`, `cont_band` and `extreme_cluster` (E1–E3, from R2). `lat`/`lon` stay in `cells.csv` and `trend_cluster` in `r1_trends.csv`, so no copied column can fall out of sync.

**`r3_normals.csv`** has one row per grid cell × calendar month. Columns: `grid_id`, `month`, `normal` (°C, the 1951–80 mean temperature).
