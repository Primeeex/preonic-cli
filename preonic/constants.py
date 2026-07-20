"""Application-wide constants."""

from __future__ import annotations

__all__ = [
    "APP_DESCRIPTION",
    "APP_NAME",
    "APP_VERSION",
    "CONFIG_FILENAME",
    "LOG_FILENAME",
    "MIN_PYTHON_VERSION",
]

APP_NAME: str = "preonic"
APP_VERSION: str = "1.0.0"
APP_DESCRIPTION: str = "A modern command-line toolkit for everyday tasks."
CONFIG_FILENAME: str = "config.yaml"
LOG_FILENAME: str = "preonic.log"
MIN_PYTHON_VERSION: tuple[int, ...] = (3, 12)
