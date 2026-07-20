"""Rich output renderers for structured data."""

from __future__ import annotations

import json
from typing import TYPE_CHECKING, Any

from rich.markdown import Markdown as RichMarkdown
from rich.syntax import Syntax
from rich.table import Table

if TYPE_CHECKING:
    from rich.console import Console

from preonic.formatters.output import console as _default_console

__all__ = [
    "render_json",
    "render_markdown",
    "render_records",
    "render_syntax",
    "render_table",
]


def render_json(
    data: Any,
    *,
    compact: bool = False,
    target: Console | None = None,
) -> None:
    """Pretty-print JSON data to a console."""
    text = json.dumps(data, indent=2, default=str, ensure_ascii=False, sort_keys=False)
    if compact:
        text = json.dumps(data, separators=(",", ":"), default=str, ensure_ascii=False)
    _get_console(target).print(Syntax(text, "json", theme="monokai"))


def render_markdown(
    content: str,
    *,
    target: Console | None = None,
) -> None:
    """Render Markdown text to a console."""
    _get_console(target).print(RichMarkdown(content))


def render_syntax(
    code: str,
    language: str = "python",
    *,
    title: str | None = None,
    target: Console | None = None,
) -> None:
    """Render syntax-highlighted code to a console."""
    syntax = Syntax(code, language, theme="monokai", line_numbers=True, word_wrap=True)
    _get_console(target).print(syntax, end="")
    if title:
        _get_console(target).print(f"  [dim]{title}[/]")
    else:
        _get_console(target).print()


def render_table(
    headers: list[str],
    rows: list[list[Any]],
    *,
    title: str | None = None,
    target: Console | None = None,
) -> None:
    """Render a table to a console."""
    table = Table(title=title, show_header=True, header_style="bold cyan")
    for header in headers:
        table.add_column(header)
    for row in rows:
        table.add_row(*(str(cell) for cell in row))
    _get_console(target).print(table)


def render_records(
    records: list[dict[str, Any]],
    *,
    title: str | None = None,
    target: Console | None = None,
) -> None:
    """Render a list of dictionaries as a table, inferring columns from keys."""
    if not records:
        _get_console(target).print("[dim]No records to display.[/]")
        return
    keys = list(records[0].keys())
    rows = [[str(r.get(k, "")) for k in keys] for r in records]
    render_table(keys, rows, title=title, target=target)


def _get_console(target: Console | None = None) -> Console:
    return target or _default_console
