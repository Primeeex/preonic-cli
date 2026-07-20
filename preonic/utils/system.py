"""System detection and platform information."""

from __future__ import annotations

import os
import platform
import sys
from typing import TypedDict

__all__ = [
    "get_platform_info",
    "get_terminal_size",
    "is_terminal",
]


class PlatformInfo(TypedDict):
    """Structured platform information."""

    system: str
    release: str
    version: str
    machine: str
    python_version: str
    python_implementation: str


def get_platform_info() -> PlatformInfo:
    """Collect and return current platform details."""
    return PlatformInfo(
        system=platform.system(),
        release=platform.release(),
        version=platform.version(),
        machine=platform.machine(),
        python_version=platform.python_version(),
        python_implementation=platform.python_implementation(),
    )


def get_terminal_size() -> tuple[int, int]:
    """Return ``(columns, rows)`` of the current terminal.

    Falls back to a sensible default (80x24) when stdout is not a terminal.
    """
    try:
        size = os.get_terminal_size()
    except OSError:
        return (80, 24)
    return (size.columns, size.lines)


def is_terminal() -> bool:
    """Return ``True`` if stdout is connected to an interactive terminal."""
    return hasattr(sys.stdout, "isatty") and sys.stdout.isatty()
