"""Application entry point.

This module exposes :func:`cli` as the top-level entry point for both
the ``preonic`` console script and ``python -m preonic``.
"""

from __future__ import annotations

from preonic.cli import create_app

__all__ = ["cli"]


def cli() -> None:
    """Create and run the application."""
    app = create_app()
    app()
