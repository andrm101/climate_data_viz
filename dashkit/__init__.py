"""dashkit: small shared building blocks for the team's Dash dashboards.

Research-question independent. A dashboard notebook imports what it needs:

    from dashkit import theme, layout, linking

theme    colours (colour-blind safe), fonts, `style()` for every Plotly figure
layout   `create_app()`, `page()`, `control()`, `chart_card()` (accessible <figure> + caption), `status()`
linking  shared state: places (`selection_store`, `register_selection`, `ids`) and a time period
         (`period_store`, `register_period`) set by dragging across a timeline
run      `run()` starts the app from Jupyter (external browser tab by default)
"""

from . import layout, linking, theme
from .run import run

__all__ = ["layout", "linking", "theme", "run"]
