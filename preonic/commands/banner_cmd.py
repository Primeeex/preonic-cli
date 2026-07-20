"""Banner display command."""

from __future__ import annotations

import typer

from preonic import __version__
from preonic.cli import BANNER
from preonic.formatters.output import console

app = typer.Typer(
    invoke_without_command=True,
    help="Display the application banner.",
)


@app.callback(invoke_without_command=True)
def banner() -> None:
    """Display the application banner."""
    console.print(BANNER.format(version=__version__))
