# climate_data_viz

Interactive visualization of European climate data (course project), built on Berkeley Earth
land temperatures.

## Setup
Python 3.13.

```bash
python -m venv .venv
# Windows:      .venv\Scripts\activate
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt
```
In VS Code, select `.venv` as the notebook kernel.

## Pipeline: run the notebooks in this order

| # | Notebook | Reads | Writes | Committed? |
|---|----------|-------|--------|-----------|
| 1 | `Exploration.ipynb` | `Data/*.csv` (raw) | nothing - findings only | |
| 2 | `Cleaning.ipynb` | `Data/*.csv` (raw) | `Data/clean/` (silver, all countries) | no, ~650 MB |
| 3 | `Gold_Warming.ipynb` | `Data/clean/city_temps.csv` | `Data/gold/warming/` (gold for one research question) | yes, ~3 MB |
| 4 | `Dashboard_Warming.ipynb` | `Data/gold/warming/` | the Dash app at http://127.0.0.1:8050 | |

- **Just want the dashboard?** The gold tables are committed, so open `Dashboard_Warming.ipynb` and
  run all cells. No raw data is needed.
- **Rebuilding from scratch?** Download *Climate Change: Earth Surface Temperature Data* from Kaggle
  (https://www.kaggle.com/datasets/berkeleyearth/climate-change-earth-surface-temperature-data),
  put the 5 CSVs in `Data/`, then run notebooks 2 → 3 → 4.
- `CLEANING.md` documents every cleaning step; `Gold_Warming.ipynb` documents every step added
  for the warming question.

## Layout

```
Data/                      raw CSVs (git-ignored)
Data/clean/                cleaned tables from Cleaning.ipynb (git-ignored)
Data/gold/<rq>/            analysis-ready tables, one folder per research question
dashkit/                   shared dashboard building blocks (research-question independent)
  theme.py                 colour-blind-safe colours, fonts, style() for every figure
  layout.py                create_app(), page(), control(), chart_card() with accessible captions
  linking.py               one shared selection: click to toggle, box/lasso to brush, clear button
  run.py                   run(app) from Jupyter - external browser tab by default
  assets/style.css         page styling
```

## Adding a dashboard for another research question

1. Copy `Gold_Warming.ipynb` → `Gold_<Topic>.ipynb`. Read from `Data/clean/` and write to
   `Data/gold/<topic>/`.
2. Copy `Dashboard_Warming.ipynb` → `Dashboard_<Topic>.ipynb`. Keep the structure
   (data → one function per view → layout → callbacks → run), then replace the data cell and the
   view functions.
3. Use `dashkit` rather than copying styles, so all dashboards look and behave the same.
   **Always pass point ids with `customdata=linking.ids(df["id"])`.** A raw pandas column
   silently breaks click and brush selection, because Plotly compresses numeric arrays.

## Team rules
- Never edit files in `Data/clean/` or `Data/gold/` by hand or from Excel. Rerun the notebook.
- A changed processing decision goes in the notebook's markdown too, so the report and the code
  stay in step.
