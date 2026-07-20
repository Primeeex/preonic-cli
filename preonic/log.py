"""Logging configuration with Rich integration."""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING

from rich.console import Console
from rich.logging import RichHandler

from preonic.constants import APP_NAME

if TYPE_CHECKING:
    from pathlib import Path

__all__ = [
    "get_logger",
    "setup_logging",
]


def setup_logging(
    level: str = "WARNING",
    log_file: Path | None = None,
    *,
    verbose: bool = False,
    quiet: bool = False,
) -> None:
    """Configure the root preonic logger.

    Parameters
    ----------
    level:
        The minimum log level to display.
    log_file:
        Optional path to a file that receives log output.
    verbose:
        When ``True`` the effective level is lowered to ``DEBUG``.
    quiet:
        When ``True`` the effective level is raised to ``ERROR``.
    """
    if verbose:
        level = "DEBUG"
    elif quiet:
        level = "ERROR"

    root_logger = logging.getLogger(APP_NAME)
    root_logger.setLevel(getattr(logging, level.upper(), logging.WARNING))

    for handler in root_logger.handlers[:]:
        root_logger.removeHandler(handler)

    rich_handler = RichHandler(
        console=Console(stderr=True),
        show_path=False,
        show_time=False,
        rich_tracebacks=True,
    )
    rich_handler.setLevel(logging.DEBUG)
    root_logger.addHandler(rich_handler)

    if log_file is not None:
        log_file.parent.mkdir(parents=True, exist_ok=True)
        file_handler = logging.FileHandler(log_file)
        file_handler.setLevel(logging.DEBUG)
        formatter = logging.Formatter(
            "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )
        file_handler.setFormatter(formatter)
        root_logger.addHandler(file_handler)


def get_logger(name: str) -> logging.Logger:
    """Return a child logger under the preonic namespace."""
    return logging.getLogger(f"{APP_NAME}.{name}")
