"""Regression checks for the calculations shared by the four dashboard notebooks."""

from pathlib import Path

import pandas as pd

from dashboard_common import (
    cluster_bars, cluster_counts, cluster_style, selected_in_country, trend_period, warming_rates,
)

GOLD = Path(__file__).resolve().parents[1] / "Data" / "gold"


def test_trend_period_respects_seasons_and_minimum_length():
    data = pd.read_csv(GOLD / "r1_seasonal.csv")
    assert trend_period(data, "annual", None) is None
    assert trend_period(data, "winter", [1900, 1904]) == [1901, 1910]
    assert trend_period(data, "annual", [2011, 2013]) == [2003, 2012]
    assert trend_period(data, "annual", [2012, 1980]) == [1980, 2012]


def test_warming_rates_match_saved_cells_and_report():
    data = pd.read_csv(GOLD / "r1_seasonal.csv")
    trends = pd.read_csv(GOLD / "r1_trends.csv").set_index("grid_id")
    for season in ("annual", "winter", "summer"):
        rates = warming_rates(data, season, [1900, 2013])
        pd.testing.assert_series_equal(rates, trends[f"rate_{season}"].sort_index(),
                                       check_names=False, atol=0.0001, rtol=0)
    assert round(warming_rates(data, "annual", [1980, 2012]).median(), 2) == 0.39


def test_country_filter_preserves_selection_order():
    cells = pd.DataFrame({"grid_id": [1, 2, 3], "country": ["France", "Italy", "France"]})
    selected = [3, 2, 1]
    assert selected_in_country(cells, "France", selected) == [3, 1]
    assert selected_in_country(cells, None, selected) == [3, 2, 1]


def test_cluster_bars_keep_counts_and_show_percentages():
    cells = pd.DataFrame({"grid_id": [1, 2, 3], "band": ["West", "West", "East"],
                          "group": ["E1", "E2", "E2"]})
    names = ["E1", "E2"]
    rows = cluster_counts(cells, "band", "group", ["East", "Centre", "West"], names, [3, 2])
    first, second = cluster_bars(rows, cluster_style(names, "extreme_cluster"))
    assert list(first.y) == ["East · 1", "West · 2", "Selection · 2"]
    assert list(first.x) == [0, 50, 0]
    assert list(second.x) == [100, 50, 100]
    assert list(second.customdata) == [1, 1, 2]
    assert list(second.text) == ["E2: 1", "E2: 1", "E2: 2"]
