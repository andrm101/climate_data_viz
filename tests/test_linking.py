"""Exercise the actual Dash callbacks, including Plotly's redraw events."""

from types import SimpleNamespace

from dash import Dash, no_update

from dashkit import linking


def test_time_brush_survives_redraw_and_resets_on_double_click(monkeypatch):
    app = Dash(__name__)
    linking.register_period(app, brush=["warming", "extremes"])
    update = app.callback_map["period.data"]["callback"].__wrapped__
    event = {"value": {"range": {"x": [2012.2, 1979.9]}}}
    monkeypatch.setattr(linking, "ctx", SimpleNamespace(triggered=[event]))
    assert update() == [1980, 2012]
    event["value"] = {"points": []}
    assert update() is no_update
    event["value"] = None
    assert update() is None


def test_box_selection_survives_redraw_and_can_be_replaced(monkeypatch):
    app = Dash(__name__)
    linking.register_selection(app, click=["plane"], brush=["plane", "rates"])
    update = app.callback_map["selection.data"]["callback"].__wrapped__
    event = {"prop_id": "plane.selectedData", "value": {"points": [
        {"customdata": 9}, {"customdata": 4}, {"customdata": 9}, {}
    ]}}
    monkeypatch.setattr(linking, "ctx", SimpleNamespace(triggered_id="plane", triggered=[event]))
    chosen = update([])
    assert chosen == [4, 9]
    event["value"] = {"points": []}
    assert update(chosen) is no_update
    event["value"] = {"points": [], "range": {"x": [0, 1], "y": [0, 1]}}
    assert update(chosen) == []
    event.update(prop_id="plane.clickData", value={"points": [{"customdata": 4}]})
    assert update(chosen) == [9]


def test_state_round_trip():
    query = linking.state_query("summer", "United Kingdom", [1980, 2012], [4, 9])
    assert linking.state_from_query(query, ["summer"], ["United Kingdom"], [4, 9]) == (
        "summer", "United Kingdom", [1980, 2012], [4, 9]
    )
