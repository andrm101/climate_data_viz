"""Start a Dash app from a notebook or a script."""

from dash import Dash


def run(app: Dash, mode: str = "external", port: int = 8050) -> None:
    """mode: "external" (link to a browser tab, default), "inline" (inside the notebook) or "tab".

    Outside Jupyter the mode is ignored and the app runs as a normal server.
    """
    app.run(jupyter_mode=mode, port=port, debug=False)
