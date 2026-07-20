"""Rich-based output formatting utilities."""

from __future__ import annotations

from typing import Any

from rich.console import Console
from rich.table import Table

__all__ = [
    "console",
    "err_console",
    "format_table",
    "print_error",
    "print_info",
    "print_success",
    "print_warning",
]

console = Console()
err_console = Console(stderr=True)


def print_error(message: str) -> None:
    """Print a formatted error message to stderr."""
    err_console.print(f"[bold red]error:[/] {message}")


def print_success(message: str) -> None:
    """Print a formatted success message."""
    console.print(f"[bold green]ok:[/] {message}")


def print_warning(message: str) -> None:
    """Print a formatted warning message to stderr."""
    err_console.print(f"[bold yellow]warn:[/] {message}")


def print_info(message: str) -> None:
    """Print a formatted info message."""
    console.print(f"[bold blue]info:[/] {message}")


def format_table(
    title: str | None = None,
    columns: list[str] | None = None,
    rows: list[list[Any]] | None = None,
    *,
    show_header: bool = True,
    header_style: str = "bold cyan",
) -> Table:
    """Create and return a pre-populated Rich :class:`Table`."""
    table = Table(title=title, show_header=show_header, header_style=header_style)
    if columns:
        for col in columns:
            table.add_column(col)
    if rows:
        for row in rows:
            table.add_row(*(str(cell) for cell in row))
    return table
