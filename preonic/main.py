"""Application entry point.

This module exposes :func:`cli` as the top-level entry point for both
the ``preonic`` console script and ``python -m preonic``.
"""

from __future__ import annotations

import os

from preonic.cli import create_app

__all__ = ["cli"]

# Shells supported by Click/Typer's completion system.
SHELL_NAMES: dict[str, str] = {
    "bash": "bash",
    "zsh": "zsh",
    "fish": "fish",
    "powershell": "powershell",
}


def _emit_completion(instruction: str) -> None:
    """Emit shell completion script by calling Click's API directly.

    Accepts both Click 8+ format (``<shell>_source``) and Typer legacy
    format (``source_<shell>``) and translates to the Typer format, then
    lets Click/Typer handle it via the normal env-var mechanism.
    """
    # Normalise to Typer's expected source_<shell> format.
    if "_" in instruction:
        a, _, b = instruction.partition("_")
        if a in SHELL_NAMES and b == "source":
            instruction = f"source_{a}"
        elif b in SHELL_NAMES and a == "source":
            pass  # already correct format
    os.environ["_PREONIC_COMPLETE"] = instruction


def _run_completion() -> bool:
    """Handle ``_PREONIC_COMPLETE`` if set, then exit.

    Returns ``True`` if completion was handled (caller should not
    continue), ``False`` otherwise.
    """
    raw = os.environ.get("_PREONIC_COMPLETE", "")
    if not raw:
        return False

    _emit_completion(raw)

    from contextlib import suppress

    # Build the app so Click/Typer knows which commands exist.
    app = create_app()
    # Call main() ourselves so we control ``prog_name``.
    with suppress(SystemExit):
        app(prog_name="preonic")
    return True


def cli() -> None:
    """Create and run the application."""
    if _run_completion():
        return
    app = create_app()
    app()
