"""Page skeleton: header, filter bar, a grid of chart cards, footer.

Every chart sits in an HTML <figure> with a <figcaption>, so screen readers get a text
description, and the caption can be updated by a callback (aria-live).
"""

from pathlib import Path

from dash import Dash, dcc, html

ASSETS = Path(__file__).resolve().parent / "assets"     # shared CSS, works from any notebook folder


def create_app(title: str) -> Dash:
    return Dash(__name__, title=title, assets_folder=str(ASSETS))


def control(label: str, component, wide: bool = False) -> html.Div:
    """A labelled filter. `component` must have an id. Use wide=True for sliders."""
    return html.Div([html.Label(label, htmlFor=component.id), component],
                    className="control wide" if wide else "control")


def chart_card(title: str, question: str, graph_id: str, caption: str = "", owner: str = "",
               wide: bool = False) -> html.Figure:
    """One view: title, the question it answers, the chart, and a caption (id = f'{graph_id}-caption').

    owner: e.g. "R2 · Member 2", shown as a small tag. wide=True spans the full page width.
    """
    return html.Figure([
        html.Div(owner, className="owner") if owner else None,
        html.H2(title),
        html.P(question, className="question"),
        dcc.Graph(id=graph_id, config={"displaylogo": False}),
        html.Figcaption(caption, id=f"{graph_id}-caption", **{"aria-live": "polite"}),
    ], className="card wide" if wide else "card")


def status(status_id: str = "status") -> html.P:
    """One line that states the current filters in words; screen readers announce changes."""
    return html.P(id=status_id, className="status", role="status", **{"aria-live": "polite"})


def page(title: str, intro: str, controls: list, cards: list, footer: str = "", extra: list = ()) -> html.Main:
    """The whole page. `extra` holds components placed above the cards: dcc.Store, status().
    An empty `intro` leaves out the paragraph under the title."""
    return html.Main([
        html.Header([html.H1(title), html.P(intro) if intro else None]),
        html.Section(controls, className="controls", **{"aria-label": "Filters"}),
        *extra,
        html.Div(cards, className="grid"),
        html.Footer(footer),
    ])
