"""Human-readable formatting utilities."""

from __future__ import annotations

import time
from datetime import UTC, datetime
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pathlib import Path

__all__ = [
    "format_bytes",
    "format_duration",
    "format_number",
    "format_path_relative",
    "format_table_name",
    "format_timestamp",
    "pluralize",
]

_BYTE_UNITS: list[tuple[int, str]] = [
    (1 << 60, "EiB"),
    (1 << 50, "PiB"),
    (1 << 40, "TiB"),
    (1 << 30, "GiB"),
    (1 << 20, "MiB"),
    (1 << 10, "KiB"),
    (1, "B"),
]


def format_bytes(n: int) -> str:
    """Format a byte count into a human-readable string (e.g. ``1.5 GiB``)."""
    if n < 0:
        return f"-{format_bytes(-n)}"
    for unit_size, unit_name in _BYTE_UNITS:
        if n >= unit_size:
            value = n / unit_size
            if value == int(value):
                return f"{int(value)} {unit_name}"
            return f"{value:.1f} {unit_name}"
    return "0 B"


def format_duration(seconds: float) -> str:
    """Format a duration in seconds into a human-readable string.

    Examples: ``"1h 23m"``, ``"45s"``, ``"12ms"``
    """
    if seconds < 0:
        return f"-{format_duration(-seconds)}"
    if seconds < 0.001:
        return f"{seconds * 1_000_000:.0f}us"
    if seconds < 1:
        return f"{seconds * 1_000:.0f}ms"
    if seconds < 60:
        return f"{seconds:.1f}s"
    minutes, secs = divmod(int(seconds), 60)
    if minutes < 60:
        return f"{minutes}m {secs}s"
    hours, mins = divmod(minutes, 60)
    return f"{hours}h {mins}m"


def format_number(n: int) -> str:
    """Format an integer with thousands separators (e.g. ``1,234,567``)."""
    return f"{n:,}"


def format_path_relative(path: Path, base: Path | None = None) -> str:
    """Format a path relative to *base*, or as-is if not relative."""
    if base is not None:
        try:
            return str(path.relative_to(base))
        except ValueError:
            pass
    return str(path)


def format_table_name(name: str) -> str:
    """Convert a snake_case identifier into a Title Case label."""
    return name.replace("_", " ").title()


def format_timestamp(
    dt: datetime | None = None,
    *,
    fmt: str = "%Y-%m-%d %H:%M:%S",
) -> str:
    """Format a datetime as a string. Defaults to current UTC time."""
    if dt is None:
        dt = datetime.now(tz=UTC)
    return dt.strftime(fmt)


def format_timestamp_unix(dt: datetime | None = None) -> float:
    """Return a Unix timestamp (seconds since epoch)."""
    if dt is None:
        return time.time()
    return dt.timestamp()


def pluralize(count: int, singular: str, plural: str | None = None) -> str:
    """Return the correct noun form: ``"1 file"`` vs ``"3 files"``."""
    if count == 1:
        return singular
    return plural if plural is not None else f"{singular}s"
