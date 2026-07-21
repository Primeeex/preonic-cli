"""Environment variable commands — list, search, export, compare, diff."""

from __future__ import annotations

import json
import os
from typing import Annotated

import typer

from preonic.core.context import get_context
from preonic.formatters.output import console, print_error, print_info, print_success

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


@app.command(name="list")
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


@app.command()
def diff(
    ctx: typer.Context,
    snapshot: Annotated[
        str | None, typer.Option("--snapshot", help="Snapshot file to compare against.")
    ] = None,
    save: Annotated[
        str | None, typer.Option("--save", help="Save current env to a snapshot file.")
    ] = None,
) -> None:
    """Compare current environment with a saved snapshot.

    Save a snapshot: preonic env diff --save snapshot.json
    Compare: preonic env diff --snapshot snapshot.json
    """
    from pathlib import Path

    obj = get_context(ctx)
    current = dict(os.environ.items())

    if save:
        save_path = Path(save)
        try:
            save_path.write_text(
                json.dumps(current, indent=2, sort_keys=True) + "\n", encoding="utf-8"
            )
        except OSError as exc:
            print_error(f"Failed to save snapshot: {exc}")
            raise typer.Exit(code=1) from exc

        if obj.json_mode:
            console.print(
                json.dumps({"saved": str(save_path.resolve()), "variables": len(current)}, indent=2)
            )
        else:
            print_success(f"Saved {len(current)} variable(s) to {save_path}")
        return

    if not snapshot:
        print_error("Provide --snapshot FILE or --save FILE.")
        raise typer.Exit(code=1)

    snap_path = Path(snapshot)
    if not snap_path.is_file():
        print_error(f"Snapshot file not found: {snapshot}")
        raise typer.Exit(code=1)

    try:
        raw: dict[str, str] = json.loads(snap_path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError) as exc:
        print_error(f"Failed to read snapshot: {exc}")
        raise typer.Exit(code=1) from exc

    previous: dict[str, str] = raw

    added: dict[str, str] = {}
    for k, v in current.items():
        if k not in previous:
            added[k] = v

    removed: dict[str, str] = {}
    for k, v in previous.items():
        if k not in current:
            removed[k] = v

    changed: dict[str, dict[str, str]] = {}
    for k in current:
        if k in previous and current[k] != previous[k]:
            changed[k] = {"old": previous[k], "new": current[k]}

    data: dict[str, object] = {"added": added, "removed": removed, "changed": changed}

    if obj.json_mode:
        console.print(json.dumps(data, indent=2))
        return

    if not added and not removed and not changed:
        print_success("No differences found.")
        return

    from rich.table import Table

    if added:
        console.print("[bold green]Added:[/]")
        table = Table(box=None, padding=(0, 2))
        table.add_column("Variable", style="bold cyan")
        table.add_column("Value")
        for k, v in sorted(added.items()):
            table.add_row(k, v)
        console.print(table)

    if removed:
        console.print("[bold red]Removed:[/]")
        table = Table(box=None, padding=(0, 2))
        table.add_column("Variable", style="bold cyan")
        table.add_column("Value")
        for k, v in sorted(removed.items()):
            table.add_row(k, v)
        console.print(table)

    if changed:
        console.print("[bold yellow]Changed:[/]")
        table = Table(box=None, padding=(0, 2))
        table.add_column("Variable", style="bold cyan")
        table.add_column("Old Value")
        table.add_column("New Value")
        for name, info in sorted(changed.items()):
            table.add_row(name, info["old"], info["new"])
        console.print(table)

    print_info(f"Summary: {len(added)} added, {len(removed)} removed, {len(changed)} changed")
