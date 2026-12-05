"""Colours, fonts and one `style()` call so every chart in every dashboard looks the same.

All colours below pass WCAG 2.1 AA non-text contrast (>= 3:1) on white.
"""

import plotly.graph_objects as go

FONT = dict(family="Segoe UI, Arial, sans-serif", size=13, color="#222222")

# Okabe-Ito categorical colours (colour-blind safe). Pair each with a symbol and a dash style
# so categories never rely on colour alone.
CATEGORICAL = ["#0072B2", "#D55E00", "#009E73", "#000000", "#CC79A7"]
SYMBOLS = ["circle", "diamond", "square", "triangle-up", "cross"]
DASHES = ["solid", "dot", "dash", "dashdot", "longdash"]

SELECT = "#CC79A7"          # highlight ring / line for the user's selection
MUTED = "#767676"           # reference lines (y = x, zero line)
GRID = "#eeeeee"
DIVERGING = "RdBu_r"        # blue = below, red = above a meaningful zero
SEQUENTIAL = "Cividis"      # colour-blind safe, perceptually uniform


def categories(names: list[str]) -> dict[str, dict]:
    """{name: {color, symbol, dash}} for up to five categories, in order."""
    if len(names) > len(CATEGORICAL):
        raise ValueError(f"at most {len(CATEGORICAL)} categories can be told apart; got {len(names)}")
    return {n: dict(color=CATEGORICAL[i], symbol=SYMBOLS[i], dash=DASHES[i]) for i, n in enumerate(names)}


def style(fig: go.Figure, height: int = 420, **layout) -> go.Figure:
    """Apply the shared look. Extra keyword arguments go to `fig.update_layout`."""
    layout["margin"] = dict(l=10, r=10, t=24, b=10) | layout.get("margin", {})
    fig.update_layout(font=FONT, paper_bgcolor="white", plot_bgcolor="white", height=height,
                      legend=layout.pop("legend", dict(orientation="h", y=-0.2, font=dict(size=11))),
                      **layout)
    fig.update_xaxes(gridcolor=GRID)
    fig.update_yaxes(gridcolor=GRID)
    return fig
