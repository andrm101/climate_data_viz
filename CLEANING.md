# Data Cleaning – Changelog

**Source:** Berkeley Earth land temperature CSVs in `Data/`. They are never modified.
**Code:** [`Cleaning.ipynb`](Cleaning.ipynb). Each step shows the code that finds the problem, then the fix. Checks follow the steps where needed (country names, grid cells), and a final check before saving verifies shapes, missing values and duplicates. The findings come from [`Exploration.ipynb`](Exploration.ipynb), except the floating-point noise (step 8), which was found during cleaning.
**Output:** `Data/clean/` (UTF-8 CSV, dates as `YYYY-MM-DD`).

## Result at a glance

| Table | Rows before | Rows after | Removed | Entities after | Notes |
|---|---:|---:|---:|---:|---|
| `global_temps.csv` | 3,192 | 3,180 | 12 | 1 | 1750-01 – 2015-12 |
| `country_temps.csv` | 577,462 | 519,235 | 58,227 | 232 countries | was 243 entities |
| `continent_temps.csv` | – | 13,790 | – | 6 continents | **new**, split from the country file |
| `state_temps.csv` | 645,675 | 620,027 | 25,648 | 241 states | 7 countries only |
| `major_city_temps.csv` | 239,177 | 228,175 | 11,002 | 100 cities | |
| `city_temps.csv` | 8,599,212 | 8,235,082 | 364,130 | 3,510 locations / 1,366 grid cells | |
| `locations.csv` | – | 3,510 | – | – | **new**, lookup table for city locations |

Breakdown of the 58,227 rows removed from the country file:
- 32,651 rows without a temperature (this includes all 764 Antarctica rows)
- 13,790 continent rows, moved to `continent_temps`
- 11,786 rows of the 4 aggregates that include overseas territories

Every regional table ends at 2013-09.

## Changes applied

### 1. Dropped rows without a temperature
- **Finding:** these rows have no `AverageTemperature`:

  | File | Rows | Share |
  |---|---:|---:|
  | country | 32,651 | 5.65 % |
  | state | 25,648 | 3.97 % |
  | major city | 11,002 | 4.60 % |
  | city | 364,130 | 4.23 % |

  The gaps fall mostly before ~1880 (up to 30 % of rows per decade) and sit *inside* the series, not only at their start. In the global file, 12 months in 1750–1752 have no measurement at all. In the country file, 739 rows have an uncertainty but no temperature, and all of them are Antarctica.
- **Change:** rows with a missing `AverageTemperature` were dropped from all regional tables. In the global table, rows without `LandAverageTemperature` were dropped; these are exactly the 12 rows where every measurement is missing.
- **Not done:** no interpolation. Gaps are mostly in years with high uncertainty, so invented values would hide that. Where a plot needs explicit gaps (`NaN` breaks in a line), rebuild them with `reindex`/`resample`.

### 2. Removed Antarctica (country file)
- **Finding:** 764 rows (1950–2013), none with a valid temperature.
- **Change:** no separate step needed: step 1 already removes all of its rows. The notebook checks that Antarctica is gone.

### 3. Moved continents to their own table
- **Finding:** the country file also contains `Africa`, `Asia`, `Europe`, `North America`, `Oceania` and `South America`. They would be double-counted in any aggregate across countries.
- **Change:** moved to `continent_temps.csv` (column `Continent`) and removed from `country_temps`.

### 4. Fixed country aggregates that include overseas territories
- **Finding:** four countries appear twice: once as a European series `X (Europe)` and once as an aggregate that includes overseas territories. Mean temperatures since 1950:

  | Name | Mean since 1950 |
  |---|---:|
  | `Denmark` | −17.56 °C (it includes Greenland: −18.09 °C) |
  | `Denmark (Europe)` | 8.34 °C |
  | `France` / `France (Europe)` | 13.28 / 10.90 °C |
  | `Netherlands` / `Netherlands (Europe)` | 10.01 / 9.62 °C |
  | `United Kingdom` / `United Kingdom (Europe)` | 8.92 / 9.08 °C |

  The city files use the plain names for cities in the European parts (e.g. Copenhagen, Århus → `Denmark`).
- **Change:** dropped the aggregates `Denmark`, `France`, `Netherlands` and `United Kingdom`, then renamed `X (Europe)` → `X`. Country names now match the city files. Overseas territories (Greenland, French Guiana, Aruba, …) stay as their own countries. After this, every country in the state, major-city and city tables also exists in `country_temps`.

### 5. Converted coordinates to numbers (city tables)
- **Finding:** `Latitude`/`Longitude` are strings such as `57.05N` / `10.33E`.
- **Change:** added signed float columns `lat` and `lon` (S/W are negative). All values are within ±90 / ±180. The original strings are kept only in `locations.csv`, which makes `city_temps.csv` about 115 MB smaller.

### 6. Added a unique city key `location_id`
- **Finding:** city names are not unique. There are 3,448 names for 3,510 locations, and 57 names are used for more than one location (Santiago in Chile, the Dominican Republic and the Philippines; 3× Springfield, USA).
- **Change:** added an integer `location_id`, one per (City, Country, Latitude, Longitude). It is the same in `city_temps` and `major_city_temps`. Lookup: `locations.csv`.

### 7. Added `grid_id` for cities that share a series
- **Finding:** city coordinates are Berkeley Earth **grid-cell centres**. 677 coordinates are shared by several cities (2,821 cities in total), and in every one of these cells the cities have **identical** values (0 cell-months disagree). Example: Århus and Aalborg (57.05N, 10.33E). So the 3,510 cities hold only **1,366 distinct series**.
- **Change:** added `grid_id` (one per unique `lat`/`lon`) to `city_temps`, `major_city_temps` and `locations`. No city was removed, because the names are still useful as labels.
- **How to use it:** for statistics, distributions or averages across cities, deduplicate on `grid_id` (e.g. `city_temps.drop_duplicates(["grid_id", "dt"])`). Otherwise dense regions such as the US, China and India are over-weighted.

### 8. Rounded floating-point noise
- **Finding:** raw values look like `1.7369999999999999`, but the source precision is 3 decimals.
- **Change:** all temperature and uncertainty columns were rounded to 3 decimals.

### 9. Added `year` and `month`
- **Change:** added integer columns `year` and `month` (at the end of every table), for annual aggregation and seasonal views.

## Deliberately not changed

| Finding | Why it was kept |
|---|---|
| Early data is very uncertain: mean uncertainty ≈ 4.0 °C in 1750–1799, compared with ≈ 0.36–0.37 °C since 1950 | This is an analysis choice. The `AverageTemperatureUncertainty` column is kept: filter (e.g. `year >= 1850`) or draw error bands per visualization. |
| `global_temps`: `LandMax/Min*` and `LandAndOcean*` are `NaN` before 1850 | The same rows hold a valid `LandAverageTemperature`. |
| Statistical outliers: 67 values (0.013 %) in the cleaned country table are > 4σ from that country's mean for the same month (72 in the raw file, which still contains continents and aggregates) | They are concentrated in the 1800s (median year 1862) with high uncertainty (median 2.13 °C vs 0.57 °C overall). Raw extremes are physically plausible (Sakha −45 °C, Kuwait 39 °C, Norilsk −43 °C). |
| `major_city_temps` is an exact subset of `city_temps` (identical values) | It is kept as a small, convenient table, joinable via `location_id`. |
| City averages differ from the country series in large countries (since 1950: Canada +10 °C, Russia +8.7 °C, China +6 °C, US +5.5 °C, Bolivia −9.5 °C; median gap 0.5 °C) | Not a data error: cities cluster in populated (warmer or high-altitude) regions. Use `country_temps` for country-level values. |
| Non-ASCII names (Åland, Århus, Ürümqi, …) | They load correctly as UTF-8 (visible in the first rows shown in section 2 of `Exploration.ipynb`). No change needed. |

## Column reference (cleaned files)

| File | Columns |
|---|---|
| `global_temps.csv` | `dt, LandAverageTemperature, LandAverageTemperatureUncertainty, LandMaxTemperature, LandMaxTemperatureUncertainty, LandMinTemperature, LandMinTemperatureUncertainty, LandAndOceanAverageTemperature, LandAndOceanAverageTemperatureUncertainty, year, month` |
| `country_temps.csv` | `dt, AverageTemperature, AverageTemperatureUncertainty, Country, year, month` |
| `continent_temps.csv` | `dt, AverageTemperature, AverageTemperatureUncertainty, Continent, year, month` |
| `state_temps.csv` | `dt, AverageTemperature, AverageTemperatureUncertainty, State, Country, year, month` |
| `city_temps.csv`, `major_city_temps.csv` | `dt, AverageTemperature, AverageTemperatureUncertainty, City, Country, lat, lon, location_id, grid_id, year, month` |
| `locations.csv` | `City, Country, Latitude, Longitude, lat, lon, location_id, grid_id` |

Loading example:

```python
import pandas as pd

city = pd.read_csv("Data/clean/city_temps.csv")
series = city.drop_duplicates(["grid_id", "dt"])  # one row per distinct series and month
```
