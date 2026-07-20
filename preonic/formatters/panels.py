"""Rich panel builder utilities."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from rich.panel import Panel
from rich.text import Text

if TYPE_CHECKING:
    from rich.console import RenderableType

__all__ = [
    "build_info_panel",
    "build_key_value_panel",
    "build_panel",
    "build_status_panel",
]


def build_panel(
    content: RenderableType,
    *,
    title: str | None = None,
    border_style: str = "cyan",
    padding: tuple[int, int] = (1, 2),
) -> Panel:
    """Create a :class:`Rich.panel.Panel` with sensible defaults."""
    return Panel(content, title=title, border_style=border_style, padding=padding)


def build_key_value_panel(
    items: dict[str, Any],
    *,
    title: str | None = None,
    border_style: str = "cyan",
    key_style: str = "bold cyan",
) -> Panel:
    """Build a panel displaying key-value pairs."""
    from rich.table import Table

    table = Table(show_header=False, box=None, padding=(0, 2))
    table.add_column("Key", style=key_style)
    table.add_column("Value")
    for key, value in items.items():
        table.add_row(key, str(value))
    return Panel(table, title=title, border_style=border_style)


def build_info_panel(
    title: str,
    items: dict[str, str],
    *,
    border_style: str = "cyan",
) -> Panel:
    """Build an info panel with a bold title and key-value pairs."""
    return build_key_value_panel(items, title=f"[bold]{title}[/]", border_style=border_style)


def build_status_panel(
    status: str,
    message: str,
    *,
    status_style: str = "bold green",
    border_style: str = "green",
) -> Panel:
    """Build a status panel with a colored status indicator."""
    text = Text()
    text.append(f"{status}: ", style=status_style)
    text.append(message)
    return Panel(text, border_style=border_style)
