# climate_data_viz

Course project (Visualization): an interactive Dash dashboard on Berkeley Earth land temperatures.

**Research question (Option A):** *How has warming since 1900 changed both typical and extreme
temperatures across European cities, and do places that warm in similar ways also show similar
changes in extremes?* **Users:** science journalists and climate communicators.
**Deadline:** 22 December, 08:00.

| Document | What it covers |
|---|---|
| [RESEARCH_QUESTIONS.md](RESEARCH_QUESTIONS.md) | The four options considered; the choice (A) and the requirements R1–R3 |
| [WALKTHROUGH.md](WALKTHROUGH.md) | How and why everything was decided; design rationale; exam Q&A. **Start here.** |
| [CLEANING.md](CLEANING.md) | Every cleaning step (raw → `Data/clean`) |
| [GOLD.md](GOLD.md) | Every gold-table decision (`Data/clean` → `Data/gold`) |

## Setup
Python 3.13.

```bash
python -m venv .venv
# Windows:      .venv\Scripts\activate
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt
```
In VS Code, select `.venv` as the notebook kernel.

## Run the dashboards (no raw data needed)
The gold tables are committed. Use **Run All** in each of the four dashboard notebooks with a separate kernel for each. Leave all four running so the links between pages work. Start with the team page.

| Notebook | What | URL |
|---|---|---|
| `Dashboard_Team.ipynb` | The one linked team page: the storyline in five steps (warming, extremes, twin maps, agreement, geographic bands) | http://127.0.0.1:8050 |
| `Dashboard_R1_Trends.ipynb` | R1 in depth (Member 1): 4 views, time brush recalculates every rate | http://127.0.0.1:8051 |
| `Dashboard_R2_Extremes.ipynb` | R2 in depth (Member 2): 3 views on extreme warm and cold months | http://127.0.0.1:8052 |
| `Dashboard_R3_Geography.ipynb` | R3 in depth (Member 3): 4 views on whether the trend and extreme clusters follow geography | http://127.0.0.1:8053 |

Restart the kernel to stop an app.

## Pipeline (rebuild from scratch)

| # | Notebook | Reads | Writes | Owner |
|---|---|---|---|---|
| 1 | `Exploration.ipynb` | `Data/*.csv` (raw) | findings only | team |
| 2 | `Cleaning.ipynb` | `Data/*.csv` (raw) | `Data/clean/` (git-ignored, ~620 MB) | team |
| 3 | `Gold_Shared.ipynb` | `Data/clean/city_temps.csv` | `Data/gold/cells.csv`, `monthly.csv` | team |
| 4a | `Gold_R1_Trends.ipynb` | shared gold | `Data/gold/r1_seasonal.csv`, `r1_trends.csv` | Member 1 |
| 4b | `Gold_R2_Extremes.ipynb` | shared gold | `Data/gold/r2_extremes.csv`, `r2_profiles.csv` | Member 2 |
| 4c | `Gold_R3_Geography.ipynb` | shared gold + R1 (+ R2) | `Data/gold/r3_geography.csv`, `r3_normals.csv` (rerun whenever R1 or R2 change) | Member 3 |
| 5 | `Dashboard_Team.ipynb`, `Dashboard_R1_Trends.ipynb`, `Dashboard_R2_Extremes.ipynb`, `Dashboard_R3_Geography.ipynb` | `Data/gold/` | Dash apps | |

The raw data comes from Kaggle, *Climate Change: Earth Surface Temperature Data* (Berkeley Earth):
https://www.kaggle.com/datasets/berkeleyearth/climate-change-earth-surface-temperature-data.
Put its 5 CSVs in `Data/`.

## Layout

```
Data/                 raw CSVs (git-ignored)
Data/clean/           cleaned tables (git-ignored)
Data/gold/            analysis-ready tables (committed)
dashboard_common.py   shared warming rates, time ranges, selections, maps and cluster bars
dashkit/              shared dashboard building blocks, research-question independent
  theme.py            colour-blind-safe colours + shape + dash per category; style() for figures
  layout.py           create_app, page, control, chart_card (accessible <figure>), status line
  linking.py          shared state: selected places (click / brush) and a time period (time brush)
  run.py              run(app) from Jupyter (external browser tab by default)
  assets/style.css    page styling
```

## Working on your requirement
1. Build your gold table in your `Gold_R*.ipynb`. For each step, write a **Decision** and a **Why**, add `assert` checks, and record the decisions in `GOLD.md`.
2. Keep the graph IDs stable when editing the five team steps. Run `python -m pytest -q tests` to check selection callbacks, calculations and cluster bars.
3. Use `dashkit` rather than copying styles. **Always pass point ids as `customdata=linking.ids(df["grid_id"])`**: a raw pandas column silently breaks click and brush selection.
4. Work in your own notebooks to avoid notebook merge conflicts. Coordinate before editing `Dashboard_Team.ipynb`, because everyone touches it.

## Team rules
- Never edit files in `Data/clean/` or `Data/gold/` by hand or from Excel. Rerun the notebook.
- A changed decision goes in the notebook's markdown **and** in `GOLD.md`, so the report and the code agree.
