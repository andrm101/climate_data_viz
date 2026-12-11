"""Shared state that links all views: a selection of places and a time period.

Places: a dcc.Store holds a list of selected ids. Views put the id of each point in
`customdata=ids(...)`. Clicking a point toggles it; brushing (box / lasso) replaces the
selection; a button clears it.

Period: a second dcc.Store holds [first_year, last_year], or None for the whole period.
Dragging horizontally across a timeline sets it; double-clicking the timeline or the clear
button resets it.

Every view reads both stores and highlights the selection / period.

Across dashboards: links to another dashboard carry the filters in the address
(`state_query`); the opened dashboard reads them once, on load (`register_url_state`).
"""

import math
from urllib.parse import parse_qs, urlencode

import pandas as pd
from dash import Dash, Input, Output, State, ctx, dcc


def ids(values: pd.Series) -> list:
    """Point ids for `customdata`. ALWAYS use this rather than passing a pandas column.

    Plotly sends numeric arrays in a compressed binary form, and Dash's click/selection events
    cannot read ids from it: clicks would silently select nothing. A plain list avoids that.
    """
    return values.tolist()


def selection_store(store_id: str = "selection") -> dcc.Store:
    return dcc.Store(id=store_id, data=[])


def _point_id(point: dict):
    cd = point.get("customdata")
    return cd[0] if isinstance(cd, list) else cd


def register_selection(app: Dash, store_id: str = "selection", click: list[str] = (),
                       brush: list[str] = (), clear: str | None = None) -> None:
    """Wire graphs to the store. `click` / `brush` are graph ids, `clear` a button id."""
    inputs = ([Input(g, "clickData") for g in click] + [Input(g, "selectedData") for g in brush]
              + ([Input(clear, "n_clicks")] if clear else []))

    @app.callback(Output(store_id, "data"), *inputs, State(store_id, "data"), prevent_initial_call=True)
    def _update(*args):
        selected, trigger = args[-1], ctx.triggered_id
        event = ctx.triggered[0]["value"] if ctx.triggered else None
        if trigger == clear:
            return []
        if trigger in click and ctx.triggered[0]["prop_id"].endswith("clickData"):
            pid = _point_id(event["points"][0]) if event else None
            if pid is None:
                return selected
            return [s for s in selected if s != pid] if pid in selected else selected + [pid]
        if trigger in brush:
            if not event:                       # brush cleared by double-click: keep the selection
                return selected
            return sorted({_point_id(p) for p in event["points"] if _point_id(p) is not None})
        return selected


def period_store(store_id: str = "period") -> dcc.Store:
    return dcc.Store(id=store_id, data=None)


def register_period(app: Dash, store_id: str = "period", brush: list[str] = (), clear: str | None = None) -> None:
    """Wire timeline graphs (x = year) to the period store.

    Give those graphs `dragmode="select", selectdirection="h"` so a drag selects a time span.
    """
    inputs = [Input(g, "selectedData") for g in brush] + ([Input(clear, "n_clicks")] if clear else [])

    @app.callback(Output(store_id, "data"), *inputs, prevent_initial_call=True)
    def _update(*_):
        event = ctx.triggered[0]["value"] if ctx.triggered else None
        if ctx.triggered_id == clear or not event or "range" not in event:
            return None                             # cleared, or brush removed by double-click
        x0, x1 = sorted(event["range"]["x"])
        # Keep the years whose point lies inside the drag. Yearly points sit at x = year; monthly
        # points at x = year + (month - 1) / 12, so a drag ending in late 1945 means 1945.
        first, last = math.ceil(x0), math.floor(x1)
        if first > last:                            # a drag narrower than one year
            first = last = int(round((x0 + x1) / 2))
        return [first, last]


def state_query(season, country, period, selected) -> str:
    """The filters as a query string for a link to another dashboard,
    e.g. '?season=summer&country=France&period=1980-2000&places=858,859'. Empty filters are left out."""
    q = {"season": season}
    if country:
        q["country"] = country
    if period:
        q["period"] = f"{period[0]}-{period[1]}"
    if selected:
        q["places"] = ",".join(str(p) for p in selected)
    return "?" + urlencode(q)


def state_from_query(search, seasons, countries, places) -> tuple:
    """(season, country, period, selected) from a query string made by `state_query`.
    Unknown or malformed values fall back to the defaults: whole year, all of Europe, no period, no places."""
    args = {k: v[0] for k, v in parse_qs((search or "").lstrip("?")).items()}
    season = args.get("season") if args.get("season") in seasons else "annual"
    country = args.get("country") if args.get("country") in set(countries) else None
    try:
        first, last = (int(y) for y in args["period"].split("-"))
        period = [min(first, last), max(first, last)]
    except (KeyError, ValueError):
        period = None
    known = set(places)
    selected = [int(p) for p in args.get("places", "").split(",") if p.isdigit() and int(p) in known]
    return season, country, period, selected


def url_store(location_id: str = "url") -> dcc.Location:
    """Gives callbacks the page address. Put it in the layout next to the stores."""
    return dcc.Location(id=location_id)


def register_url_state(app: Dash, seasons, countries, places, location_id: str = "url",
                       season: str = "season", country: str = "country",
                       selection: str = "selection", period: str = "period") -> None:
    """On page load, copy the filters in the address into the season / country controls and the stores.

    The stores are also written by the click and brush callbacks; Dash allows that with
    allow_duplicate=True, and "initial_duplicate" lets this callback still run on page load.
    """
    @app.callback(Output(season, "value"), Output(country, "value"),
                  Output(selection, "data", allow_duplicate=True), Output(period, "data", allow_duplicate=True),
                  Input(location_id, "search"), prevent_initial_call="initial_duplicate")
    def _apply(search):
        season_value, country_value, period_value, selected = state_from_query(search, seasons, countries, places)
        return season_value, country_value, selected, period_value


def period_label(period) -> str:
    return "the whole period" if not period else f"{period[0]}-{period[1]}"
