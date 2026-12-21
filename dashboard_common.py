"""Calculations and chart elements shared by the climate dashboards."""

import pandas as pd
import plotly.graph_objects as go

from dashkit import linking, theme

SEASONS = {"annual": "Whole year", "winter": "Winter (Dec-Feb)", "summer": "Summer (Jun-Aug)"}
MIN_YEARS = 10  # Shorter periods give unstable warming rates.


def selected_in_country(cells, country, selected):
    """Keep the original selection order when filtering by country."""
    if not country or not selected:
        return selected
    visible = set(cells.loc[cells["country"] == country, "grid_id"])
    return [grid_id for grid_id in selected if grid_id in visible]


def trend_period(seasonal, season, period):
    """Clip the brush to available years, then widen short intervals forward if possible."""
    if not period:
        return None
    years = seasonal.loc[seasonal["season"] == season, "year"]
    lo, hi = int(years.min()), int(years.max())
    first, last = sorted(min(hi, max(lo, year)) for year in period)
    if last - first + 1 < MIN_YEARS:
        last = min(first + MIN_YEARS - 1, hi)
        first = last - MIN_YEARS + 1
    return [int(first), int(last)]


def warming_rates(seasonal, season, period):
    """Least-squares warming rate in °C per decade for each grid cell."""
    data = seasonal[(seasonal["season"] == season) & seasonal["year"].between(*period)]
    ids = data["grid_id"]
    years = data["year"] - data.groupby("grid_id")["year"].transform("mean")
    slope = (years * data["anomaly"]).groupby(ids).sum() / (years ** 2).groupby(ids).sum()
    return (slope * 10).rename("rate")


def cluster_style(names, kind):
    """Use the same symbols, colours and hatching on the team and detail pages."""
    styles = theme.categories(names)
    if kind == "extreme_cluster":
        for name, colour in zip(names, [theme.CATEGORICAL[1], theme.TEXT, theme.MUTED]):
            styles[name]["color"] = colour
    for name, pattern in zip(names, ["", "/", "x"]):
        styles[name]["pattern"] = pattern
    return styles


def cluster_counts(loc, group_by, cluster, order, names, selected):
    """Count cells per cluster, including the selection as a separate comparison row."""
    rows = pd.crosstab(loc[group_by], loc[cluster]).reindex(index=order, columns=names, fill_value=0)
    rows.index = [f"{label} · {count}" for label, count in zip(rows.index, rows.sum(axis=1))]
    if selected:
        sel = loc[loc["grid_id"].isin(selected)]
        rows.loc[f"Selection · {len(sel)}"] = sel[cluster].value_counts().reindex(names, fill_value=0)
    return rows[rows.sum(axis=1) > 0]


def cluster_bars(rows, style):
    """Scale each bar to 100% and keep the original cell counts for labels and hover."""
    share = rows.div(rows.sum(axis=1).replace(0, float("nan")), axis=0) * 100
    bars = []
    for c in rows.columns:
        bars.append(go.Bar(
            y=share.index, x=share[c], orientation="h", name=c, customdata=rows[c].tolist(),
            marker=dict(color=style[c]["color"], line=dict(color=theme.SURFACE, width=1),
                        pattern=dict(shape=style[c]["pattern"], fgcolor=theme.BG, fgopacity=0.35, size=8)),
            text=[f"{c}: {n}" if n else "" for n in rows[c]], textposition="inside", insidetextanchor="middle",
            textfont=dict(color=theme.BG, size=12),
            hovertemplate="%{y}<br>" + c + ": %{customdata} places (%{x:.0f}%)<extra></extra>"))
    return bars


def map_figure(loc, cluster, style, value, title, hover, cmin, cmax, selected, country):
    """One map: a trace per cluster (symbol), colour = `value`, a yellow ring around the selection."""
    fig = go.Figure()
    for i, c in enumerate(sorted(style)):
        part = loc[loc[cluster] == c]
        fig.add_trace(go.Scattergeo(
            lon=part["lon"], lat=part["lat"], customdata=linking.ids(part["grid_id"]), name=c, mode="markers",
            text=part["name"] + " (" + part["country"] + ")",
            marker=dict(symbol=style[c]["symbol"], size=9, color=part[value], colorscale=theme.SEQUENTIAL,
                        cmin=cmin, cmax=cmax, line=dict(width=0.6, color=theme.MUTED), showscale=(i == 0),
                        colorbar=dict(title=dict(text=title), len=0.8, thickness=12)),
            hovertemplate="%{text}<br>" + hover + "<extra>" + c + "</extra>"))
    sel = loc[loc["grid_id"].isin(selected)]
    fig.add_trace(go.Scattergeo(lon=sel["lon"], lat=sel["lat"], mode="markers", name="Selected", hoverinfo="skip",
                                marker=dict(size=16, color="rgba(0,0,0,0)", line=dict(width=2.5, color=theme.SELECT))))
    fig.update_geos(projection_type="azimuthal equal area", showcountries=True, showland=True,
                    lonaxis_range=[loc["lon"].min() - 2, loc["lon"].max() + 2],
                    lataxis_range=[loc["lat"].min() - 1.5, loc["lat"].max() + 1.5],
                    center=dict(lon=loc["lon"].mean(), lat=loc["lat"].mean()))
    return theme.style(fig, uirevision=f"map|{country}", margin=dict(t=10))
