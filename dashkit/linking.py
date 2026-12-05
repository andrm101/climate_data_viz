"""Shared state that links all views: a selection of places and a time period.

Places: a dcc.Store holds a list of selected ids. Views put the id of each point in
`customdata=ids(...)`. Clicking a point toggles it; brushing (box / lasso) replaces the
selection; a button clears it.

Period: a second dcc.Store holds [first_year, last_year], or None for the whole period.
Dragging horizontally across a timeline sets it; double-clicking the timeline or the clear
button resets it.

Every view reads both stores and highlights the selection / period.
"""

import math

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


def period_label(period) -> str:
    return "the whole period" if not period else f"{period[0]}-{period[1]}"
