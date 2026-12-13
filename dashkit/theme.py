"""Colours, fonts and one `style()` call so every chart in every dashboard looks the same.

Palette C, "Heat Sequential · Dark": a dark page, an inferno-style sequential ramp for
temperatures, and four categorical colours for separate series.
"""

import plotly.graph_objects as go

# Dashboard UI
BG = "#0E1621"              # page background
SURFACE = "#172231"         # cards, plot area
TEXT = "#E8EEF4"
MUTED = "#9AA8B8"           # secondary text, reference lines (y = x, zero line)
GRID = "#26344A"            # gridlines, the shaded period, land on maps
SELECT = "#F9C74F"          # highlight: ring / line for the user's selection

FONT = dict(family="Segoe UI, Arial, sans-serif", size=13, color=TEXT)

# Sequential ramp, low -> high, monotonic in lightness (dark = cold, bright = warm).
RAMP = ["#1B0C41", "#4A0C6B", "#781C6D", "#A52C60", "#CF4446", "#ED6925", "#FB9B06", "#F7D13D", "#FCFFA4"]
# The darkest step almost disappears on the dark background, so colour scales start at step 2.
SEQUENTIAL = [[i / (len(RAMP) - 2), c] for i, c in enumerate(RAMP[1:])]

# Categorical colours for separate series. The palette's yellow is kept for SELECT only, so
# the selection never looks like a category. Pair each with a symbol and a dash style so
# categories never rely on colour alone.
CATEGORICAL = ["#4CC9F0", "#90BE6D", "#F3722C"]
SYMBOLS = ["circle", "triangle-up", "square"]
DASHES = ["solid", "dot", "dash"]


def categories(names: list[str]) -> dict[str, dict]:
    """{name: {color, symbol, dash}} for up to three categories, in order."""
    if len(names) > len(CATEGORICAL):
        raise ValueError(f"at most {len(CATEGORICAL)} categories can be told apart; got {len(names)}")
    return {n: dict(color=CATEGORICAL[i], symbol=SYMBOLS[i], dash=DASHES[i]) for i, n in enumerate(names)}


def style(fig: go.Figure, height: int = 420, **layout) -> go.Figure:
    """Apply the shared look. Extra keyword arguments go to `fig.update_layout`."""
    layout["margin"] = dict(l=10, r=10, t=24, b=10) | layout.get("margin", {})
    fig.update_layout(font=FONT, paper_bgcolor=SURFACE, plot_bgcolor=SURFACE, height=height,
                      legend=layout.pop("legend", dict(orientation="h", y=-0.2, font=dict(size=11))),
                      modebar=dict(bgcolor="rgba(0,0,0,0)", color=MUTED, activecolor=TEXT),
                      **layout)
    fig.update_xaxes(gridcolor=GRID, zerolinecolor=GRID, linecolor=GRID)
    fig.update_yaxes(gridcolor=GRID, zerolinecolor=GRID, linecolor=GRID)
    fig.update_geos(bgcolor=SURFACE, landcolor=GRID, countrycolor=BG, coastlinecolor=MUTED)
    return fig
