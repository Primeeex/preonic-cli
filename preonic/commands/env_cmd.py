"""Environment variable commands — list, search, export, compare."""

from __future__ import annotations

import json
import os
from typing import Annotated

import typer

from preonic.core.context import get_context
from preonic.formatters.output import console, print_info

app = typer.Typer(
    name="env",
    help="List, search, export, and compare environment variables.",
    no_args_is_help=True,
    callback=lambda: None,
)


@app.callback(invoke_without_command=True)
def _main(ctx: typer.Context) -> None:
    if ctx.invoked_subcommand is not None:
        return
    console.print("Use [cyan]'preonic env --help'[/] for available commands.")


@app.command()
def list_vars(
    ctx: typer.Context,
    sort: Annotated[bool, typer.Option("--sort", "-s", help="Sort by variable name.")] = True,
    prefix: Annotated[str | None, typer.Option("--prefix", "-p", help="Filter by prefix.")] = None,
) -> None:
    """List environment variables."""
    obj = get_context(ctx)

    env = dict(os.environ.items())

    if prefix:
        env = {k: v for k, v in env.items() if k.startswith(prefix)}

    if sort:
        env = dict(sorted(env.items()))

    data = {"variables": env, "count": len(env), "prefix": prefix}

    if obj.json_mode:
        console.print(json.dumps(data, indent=2))
        return

    from rich.table import Table

    table = Table(box=None, padding=(0, 2))
    table.add_column("Variable", style="bold cyan")
    table.add_column("Value")

    for key, val in env.items():
        table.add_row(key, val)

    console.print(table)
    print_info(f"Total: {len(env)} variable(s)")


@app.command()
def search(
    ctx: typer.Context,
    query: Annotated[str, typer.Argument(help="Search term to find in env var names or values.")],
) -> None:
    """Search environment variables by name or value."""
    obj = get_context(ctx)

    results = {}
    query_lower = query.lower()
    for key, val in os.environ.items():
        if query_lower in key.lower() or query_lower in val.lower():
            results[key] = val

    data = {"query": query, "results": results, "count": len(results)}

    if obj.json_mode:
        console.print(json.dumps(data, indent=2))
        return

    if not results:
        print_info(f"No environment variables match '{query}'.")
        return

    from rich.table import Table

    table = Table(box=None, padding=(0, 2))
    table.add_column("Variable", style="bold cyan")
    table.add_column("Value")

    for key, val in results.items():
        table.add_row(key, val)

    console.print(table)
    print_info(f"Found {len(results)} match(es)")


@app.command()
def export(
    ctx: typer.Context,
    fmt: Annotated[
        str, typer.Option("--format", "-f", help="Export format: shell, json, csv.")
    ] = "shell",
    prefix: Annotated[str | None, typer.Option("--prefix", "-p", help="Filter by prefix.")] = None,
) -> None:
    """Export environment variables in a specified format."""
    obj = get_context(ctx)

    env = dict(os.environ.items())
    if prefix:
        env = {k: v for k, v in env.items() if k.startswith(prefix)}

    if fmt == "json":
        output = json.dumps(env, indent=2, sort_keys=True)
    elif fmt == "csv":
        lines = ["variable,value"]
        for key, val in sorted(env.items()):
            escaped = val.replace('"', '""')
            lines.append(f'"{key}","{escaped}"')
        output = "\n".join(lines)
    else:
        lines = []
        for key, val in sorted(env.items()):
            escaped = val.replace("'", "'\\''")
            lines.append(f"export {key}='{escaped}'")
        output = "\n".join(lines)

    data = {"format": fmt, "count": len(env), "output": output}

    if obj.json_mode:
        console.print(json.dumps(data, indent=2))
        return

    console.print(output)


@app.command()
def compare(
    ctx: typer.Context,
) -> None:
    """Compare current env vars with a snapshot of the environment."""
    obj = get_context(ctx)
    current = dict(os.environ.items())

    if obj.json_mode:
        console.print(json.dumps({"variables": current, "count": len(current)}, indent=2))
        return

    from rich.table import Table

    table = Table(box=None, padding=(0, 2))
    table.add_column("Variable", style="bold cyan")
    table.add_column("Value")

    for key, val in sorted(current.items()):
        table.add_row(key, val)

    console.print(table)
    print_info(f"Total: {len(current)} variable(s) in current environment")
