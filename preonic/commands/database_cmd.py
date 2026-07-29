"""Database commands — SQLite inspection, queries, and export."""

from __future__ import annotations

import json
from typing import Annotated, Any

import typer

from preonic.core.context import get_context
from preonic.formatters.output import console, print_error, print_info, print_success

app = typer.Typer(
    name="database",
    help="SQLite database inspection, queries, and table export.",
    callback=lambda: None,
)


@app.callback(invoke_without_command=True)
def _main(ctx: typer.Context) -> None:
    if ctx.invoked_subcommand is not None:
        return
    console.print("Use [cyan]'preonic database --help'[/] for available commands.")


@app.command(name="sqlite-info")
def sqlite_info_cmd(
    ctx: typer.Context,
    db_path: Annotated[str, typer.Argument(help="Path to the SQLite database file.")],
) -> None:
    """Show metadata about a SQLite database."""
    from preonic.services.database_service import DatabaseService

    obj = get_context(ctx)

    try:
        result = DatabaseService.sqlite_info(db_path)
    except Exception as exc:
        print_error(str(exc))
        raise typer.Exit(code=1) from exc

    if obj.json_mode:
        typer.echo(json.dumps(result, indent=2, default=str))
        return

    from rich.table import Table

    table = Table(show_header=False, box=None, padding=(0, 2))
    table.add_column("Property", style="bold cyan")
    table.add_column("Value")

    table.add_row("Path", result["path"])
    table.add_row("Size", f"{result['size_bytes']:,} bytes")
    table.add_row("Encoding", result["encoding"])
    table.add_row("Journal Mode", result["journal_mode"])
    table.add_row("Page Count", str(result["page_count"]))
    table.add_row("Page Size", f"{result['page_size']:,} bytes")
    table.add_row("Tables", str(result["table_count"]))
    table.add_row("Views", str(result["view_count"]))

    console.print(table)

    if result["tables"]:
        console.print()
        tables_table = Table(title="Tables", box=None, padding=(0, 2))
        tables_table.add_column("Name", style="bold")
        for name in result["tables"]:
            tables_table.add_row(name)
        console.print(tables_table)

    if result["views"]:
        console.print()
        views_table = Table(title="Views", box=None, padding=(0, 2))
        views_table.add_column("Name", style="bold")
        for name in result["views"]:
            views_table.add_row(name)
        console.print(views_table)


@app.command(name="sqlite-query")
def sqlite_query_cmd(
    ctx: typer.Context,
    db_path: Annotated[str, typer.Argument(help="Path to the SQLite database file.")],
    query: Annotated[str, typer.Argument(help="SQL query to execute (SELECT only).")],
) -> None:
    """Execute a read-only query on a SQLite database."""
    from preonic.services.database_service import DatabaseService

    obj = get_context(ctx)

    try:
        result = DatabaseService.sqlite_query(db_path, query)
    except Exception as exc:
        print_error(str(exc))
        raise typer.Exit(code=1) from exc

    if obj.json_mode:
        typer.echo(json.dumps(result, indent=2, default=str))
        return

    columns: list[str] = result["columns"]
    rows: list[list[Any]] = result["rows"]

    if not columns:
        print_info("Query returned no columns.")
        return

    from rich.table import Table

    table = Table(box=None, padding=(0, 2))
    for col in columns:
        table.add_column(col, style="bold cyan")

    for row in rows:
        table.add_row(*(str(cell) for cell in row))

    console.print(table)
    print_info(f"{result['row_count']} row(s) returned")


@app.command(name="sqlite-export")
def sqlite_export_cmd(
    ctx: typer.Context,
    db_path: Annotated[str, typer.Argument(help="Path to the SQLite database file.")],
    table: Annotated[str, typer.Argument(help="Table or view to export.")],
    output: Annotated[str | None, typer.Option("--output", "-o", help="Output file path.")] = None,
    fmt: Annotated[str, typer.Option("--format", "-f", help="Export format: csv or json.")] = "csv",
) -> None:
    """Export a table from a SQLite database to CSV or JSON."""
    from preonic.services.database_service import DatabaseService

    obj = get_context(ctx)

    if output is None:
        suffix = ".csv" if fmt == "csv" else ".json"
        output = f"{table}{suffix}"

    try:
        result = DatabaseService.sqlite_export(db_path, table, output, fmt=fmt)
    except Exception as exc:
        print_error(str(exc))
        raise typer.Exit(code=1) from exc

    if obj.json_mode:
        typer.echo(json.dumps(result, indent=2, default=str))
        return

    print_success(f"Exported {result['row_count']} row(s) from '{table}' to {result['output']}")
