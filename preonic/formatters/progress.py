"""Progress infrastructure built on Rich Progress."""

from __future__ import annotations

from contextlib import contextmanager
from typing import TYPE_CHECKING, Any

from rich.progress import (
    BarColumn,
    DownloadColumn,
    MofNCompleteColumn,
    Progress,
    SpinnerColumn,
    TextColumn,
    TimeRemainingColumn,
    TransferSpeedColumn,
)

if TYPE_CHECKING:
    from collections.abc import Iterator

    from rich.console import Console

__all__ = [
    "DownloadProgress",
    "SpinnerProgress",
    "TaskProgress",
    "byte_progress",
    "download_progress",
    "spinner",
    "task_progress",
]

_BASE_COLUMNS = [
    SpinnerColumn(),
    TextColumn("[bold blue]{task.description}[/]"),
    BarColumn(),
    MofNCompleteColumn(),
    TimeRemainingColumn(),
]

_DOWNLOAD_COLUMNS = [
    SpinnerColumn(),
    TextColumn("[bold blue]{task.description}[/]"),
    BarColumn(),
    DownloadColumn(),
    TransferSpeedColumn(),
    TimeRemainingColumn(),
]

_SPIN_COLUMNS = [
    SpinnerColumn(),
    TextColumn("[bold blue]{task.description}[/]"),
]

TaskProgress = Progress
SpinnerProgress = Progress
DownloadProgress = Progress


def _make_progress(columns: list[Any], *, console: Console | None = None) -> Progress:
    return Progress(*columns, console=console, transient=True)


@contextmanager
def task_progress(
    description: str = "Working...",
    *,
    total: int | None = None,
    console: Console | None = None,
) -> Iterator[Progress]:
    """Context manager that yields a Rich Progress with task/progress bars."""
    progress = _make_progress(_BASE_COLUMNS, console=console)
    with progress:
        progress.add_task(description, total=total)
        yield progress


@contextmanager
def spinner(
    description: str = "Working...",
    *,
    console: Console | None = None,
) -> Iterator[Progress]:
    """Context manager that yields an indefinite spinner."""
    progress = _make_progress(_SPIN_COLUMNS, console=console)
    with progress:
        progress.add_task(description, total=None)
        yield progress


@contextmanager
def byte_progress(
    description: str = "Downloading...",
    *,
    total: int | None = None,
    console: Console | None = None,
) -> Iterator[Progress]:
    """Context manager that yields a progress bar for byte transfers."""
    progress = _make_progress(_DOWNLOAD_COLUMNS, console=console)
    with progress:
        progress.add_task(description, total=total)
        yield progress


@contextmanager
def download_progress(
    description: str = "Downloading...",
    *,
    total: int | None = None,
    console: Console | None = None,
) -> Iterator[Progress]:
    """Alias for :func:`byte_progress`."""
    with byte_progress(description, total=total, console=console) as progress:
        yield progress
