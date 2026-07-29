"""Log commands — read, search, follow, and analyze log files."""

from __future__ import annotations

import json as json_mod
from typing import Annotated

import typer

from preonic.core.context import get_context
from preonic.formatters.output import console, print_error, print_info
from preonic.utils.commands import handle_interrupt

app = typer.Typer(
    name="log",
    help="Read, search, follow, and analyze log files.",
    callback=lambda: None,
)


@app.callback(invoke_without_command=True)
def _main(ctx: typer.Context) -> None:
    if ctx.invoked_subcommand is not None:
        return
    console.print("Use [cyan]'preonic log --help'[/] for available commands.")


@app.command()
def read(
    ctx: typer.Context,
    file: Annotated[str, typer.Argument(help="Path to the log file.")],
    lines: Annotated[int, typer.Option("--lines", "-n", help="Number of lines to read.")] = 50,
    level: Annotated[
        str | None,
        typer.Option("--level", "-l", help="Filter by level (ERROR, WARNING, INFO, DEBUG)."),
    ] = None,
) -> None:
    """Read the last N log entries from a file."""
    from preonic.services.log_service import LogService

    obj = get_context(ctx)

    try:
        result = LogService.read_file(file, lines=lines, level=level)
    except Exception as exc:
        print_error(str(exc))
        raise typer.Exit(code=1) from exc

    if obj.json_mode:
        typer.echo(json_mod.dumps(result, indent=2))
        return

    console.print(result["content"], end="")

    level_info = f" filtered by [bold]{result['level_filter']}[/]" if result["level_filter"] else ""
    print_info(f"Showing {result['lines_returned']} of {result['total_lines']} lines{level_info}")


@app.command()
def search(
    ctx: typer.Context,
    file: Annotated[str, typer.Argument(help="Path to the log file.")],
    pattern: Annotated[str, typer.Argument(help="Regex pattern to search for.")],
    ignore_case: Annotated[
        bool, typer.Option("--ignore-case/-i", help="Case-insensitive search.")
    ] = True,
) -> None:
    """Search log entries matching a pattern."""
    from preonic.services.log_service import LogService

    obj = get_context(ctx)

    try:
        result = LogService.search(file, pattern, ignore_case=ignore_case)
    except Exception as exc:
        print_error(str(exc))
        raise typer.Exit(code=1) from exc

    if obj.json_mode:
        typer.echo(json_mod.dumps(result, indent=2))
        return

    if result["matches"] == 0:
        print_info(f"No matches found for '{pattern}' in {result['total_lines']} lines.")
        return

    from rich.table import Table

    table = Table(box=None, padding=(0, 2))
    table.add_column("Line", style="bold cyan", justify="right")
    table.add_column("Content")

    for entry in result["results"]:
        table.add_row(str(entry["line_number"]), entry["content"])

    console.print(table)
    print_info(f"Found {result['matches']} match(es) for '{pattern}'")


@app.command()
@handle_interrupt
def follow(
    ctx: typer.Context,
    file: Annotated[str, typer.Argument(help="Path to the log file.")],
) -> None:
    """Follow a log file in real-time (Ctrl+C to stop)."""
    from preonic.services.log_service import LogService

    try:
        LogService.follow(file)
    except Exception as exc:
        print_error(str(exc))
        raise typer.Exit(code=1) from exc


@app.command()
def analyze(
    ctx: typer.Context,
    file: Annotated[str, typer.Argument(help="Path to the log file.")],
) -> None:
    """Analyze a log file and show statistics."""
    from preonic.services.log_service import LogService

    obj = get_context(ctx)

    try:
        result = LogService.analyze(file)
    except Exception as exc:
        print_error(str(exc))
        raise typer.Exit(code=1) from exc

    if obj.json_mode:
        typer.echo(json_mod.dumps(result, indent=2))
        return

    from rich.table import Table

    # Overview table
    overview = Table(show_header=False, box=None, padding=(0, 2))
    overview.add_column("Property", style="bold cyan")
    overview.add_column("Value")

    overview.add_row("File", result["file"])
    overview.add_row("Total Lines", str(result["total_lines"]))
    overview.add_row("Avg Lines/min", str(result["avg_lines_per_minute"]))

    if result["time_range"]:
        tr = result["time_range"]
        overview.add_row("First Entry", tr["first"])
        overview.add_row("Last Entry", tr["last"])
        overview.add_row("Duration", f"{tr['duration_seconds']:.1f}s")

    console.print(overview)

    # Level distribution table
    if result["level_distribution"]:
        console.print()
        dist_table = Table(title="Level Distribution", box=None, padding=(0, 2))
        dist_table.add_column("Level", style="bold")
        dist_table.add_column("Count", justify="right")
        for level_name, count in result["level_distribution"].items():
            dist_table.add_row(level_name, str(count))
        console.print(dist_table)

    # Top messages table
    if result["top_messages"]:
        console.print()
        msg_table = Table(title="Top Messages", box=None, padding=(0, 2))
        msg_table.add_column("Count", justify="right", style="bold cyan")
        msg_table.add_column("Message")
        for entry in result["top_messages"]:
            msg_table.add_row(str(entry["count"]), entry["message"])
        console.print(msg_table)
