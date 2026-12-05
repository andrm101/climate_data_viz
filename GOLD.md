# Gold data – Changelog

**Source:** the cleaned tables in `Data/clean/` (see [CLEANING.md](CLEANING.md)).
**Code:**
- [`Gold_Shared.ipynb`](Gold_Shared.ipynb): the shared basis.
- [`Gold_R1_Trends.ipynb`](Gold_R1_Trends.ipynb): R1.
- [`Gold_R2_Extremes.ipynb`](Gold_R2_Extremes.ipynb) and [`Gold_R3_Geography.ipynb`](Gold_R3_Geography.ipynb): skeletons for Members 2 and 3.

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
| `r2_extremes.csv`, `r2_profiles.csv` | Gold_R2_Extremes | – | cell × year, cell | **Member 2: to build** |
| `r3_geography.csv` | Gold_R3_Geography | – | cell | **Member 3: to build** |

## Shared basis (`Gold_Shared.ipynb`)

### 1. Selected Europe from 1900
- **Decision:**
  - keep 38 European countries, inside 34–72° N and 25° W–45° E;
  - keep data from January 1900 to the end of the data (August 2013).
- **Why:**
  - The box removes Siberia and the Urals (78 Russian cities) and 2 Spanish island cities.
  - Before 1900 the uncertainty is ±1–4 °C (`CLEANING.md`, "Deliberately not changed").

### 2. One row per grid cell (deduplicated on `grid_id`)
- **Finding:** the 580 European cities sit in only 211 grid cells. Cities in one cell have identical values (`CLEANING.md`, step 7).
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

## R2 – Extremes (`Gold_R2_Extremes.ipynb`, Member 2) – to build

The skeleton loads the shared tables and lists the steps:
1. define an extreme month;
2. count extremes per cell and year;
3. cluster cells by their extreme profile (name the clusters **E1…Ek**);
4. checks and save.

Document each decision here in the same format.

## R3 – Geography (`Gold_R3_Geography.ipynb`, Member 3) – to build

The skeleton loads `cells` and the R1 trends and lists the steps:
1. geography measures;
2. do the clusters follow geography?;
3. checks and save.

Distance to the coast is not in the data; it would need an extra dataset.
