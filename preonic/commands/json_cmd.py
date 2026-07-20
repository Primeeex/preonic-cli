"""JSON manipulation commands."""

from __future__ import annotations

import json as json_mod
from pathlib import Path
from typing import Annotated

import typer

from preonic.core.context import get_context
from preonic.formatters.output import console, print_error, print_success

app = typer.Typer(
    invoke_without_command=True,
    help="Manipulate JSON data.",
)


@app.callback(invoke_without_command=True)
def _main(ctx: typer.Context) -> None:
    if ctx.invoked_subcommand is not None:
        return
    console.print("Use [cyan]'preonic json --help'[/] for available commands.")


def _read_input(ctx: typer.Context, file: str | None = None) -> str:
    """Read JSON from file or stdin."""
    if file:
        return Path(file).read_text(encoding="utf-8")
    import sys

    if not sys.stdin.isatty():
        return sys.stdin.read()
    print_error("No input. Pipe JSON or use --file.")
    raise typer.Exit(code=1)


def _output(ctx: typer.Context, result: str | object, *, json_mode: bool = True) -> None:
    """Output the result."""
    obj = get_context(ctx)
    if isinstance(result, str) and not json_mode:
        console.print(result)
    elif obj.json_mode or json_mode:
        if isinstance(result, str):
            console.print(result)
        else:
            console.print(json_mod.dumps(result, indent=2, default=str))
    else:
        console.print(result)


@app.command(name="format")
def format_cmd(
    ctx: typer.Context,
    file: Annotated[str | None, typer.Option("--file", "-f", help="JSON file to read.")] = None,
    indent: Annotated[int, typer.Option("--indent", help="Indentation spaces.")] = 2,
    sort: Annotated[bool, typer.Option("--sort", "-s", help="Sort object keys.")] = False,
) -> None:
    """Pretty-print JSON."""
    from preonic.services.json_service import JsonService

    get_context(ctx)
    text = _read_input(ctx, file)

    try:
        result = JsonService.format(text, indent=indent, sort_keys=sort)
        console.print(result, end="")
    except json_mod.JSONDecodeError as exc:
        print_error(f"Invalid JSON: {exc}")
        raise typer.Exit(code=1) from exc


@app.command()
def validate(
    ctx: typer.Context,
    file: Annotated[str | None, typer.Option("--file", "-f", help="JSON file to read.")] = None,
) -> None:
    """Validate JSON."""
    from preonic.services.json_service import JsonService

    obj = get_context(ctx)
    text = _read_input(ctx, file)
    result = JsonService.validate(text)

    if obj.json_mode:
        console.print(
            json_mod.dumps(
                {
                    "valid": result.valid,
                    "message": result.message,
                    "errors": result.errors,
                },
                indent=2,
            )
        )
    elif result.valid:
        print_success(result.message or "Valid JSON")
    else:
        print_error(f"Invalid JSON: {result.message}")
        for err in result.errors:
            console.print(f"  [red]{err}[/]")
        raise typer.Exit(code=1)


@app.command()
def minify(
    ctx: typer.Context,
    file: Annotated[str | None, typer.Option("--file", "-f", help="JSON file to read.")] = None,
) -> None:
    """Minify JSON (compact representation)."""
    from preonic.services.json_service import JsonService

    text = _read_input(ctx, file)
    try:
        result = JsonService.minify(text)
        console.print(result, end="")
    except json_mod.JSONDecodeError as exc:
        print_error(f"Invalid JSON: {exc}")
        raise typer.Exit(code=1) from exc


@app.command()
def sort(
    ctx: typer.Context,
    file: Annotated[str | None, typer.Option("--file", "-f", help="JSON file to read.")] = None,
    reverse: Annotated[bool, typer.Option("--reverse", "-r", help="Reverse sort order.")] = False,
) -> None:
    """Sort JSON object keys alphabetically."""
    from preonic.services.json_service import JsonService

    text = _read_input(ctx, file)
    try:
        result = JsonService.sort_keys(text, reverse=reverse)
        console.print(result, end="")
    except json_mod.JSONDecodeError as exc:
        print_error(f"Invalid JSON: {exc}")
        raise typer.Exit(code=1) from exc


@app.command()
def diff(
    ctx: typer.Context,
    file_a: Annotated[str, typer.Argument(help="First JSON file or '-' for stdin.")],
    file_b: Annotated[str, typer.Argument(help="Second JSON file or '-' for stdin.")],
) -> None:
    """Show differences between two JSON files."""
    from preonic.services.json_service import JsonService

    obj = get_context(ctx)

    if file_a == "-":
        import sys

        text_a = sys.stdin.read()
    else:
        text_a = Path(file_a).read_text(encoding="utf-8")

    if file_b == "-":
        import sys

        text_b = sys.stdin.read()
    else:
        text_b = Path(file_b).read_text(encoding="utf-8")

    try:
        diffs = JsonService.diff(text_a, text_b)
    except json_mod.JSONDecodeError as exc:
        print_error(f"Invalid JSON: {exc}")
        raise typer.Exit(code=1) from exc

    if obj.json_mode:
        console.print(json_mod.dumps(diffs, indent=2))
    elif diffs["added"] or diffs["removed"] or diffs["changed"]:
        if diffs["added"]:
            console.print("[bold green]Added keys:[/]")
            for k, v in diffs["added"].items():
                console.print(f"  [green]+ {k}: {v}[/]")
        if diffs["removed"]:
            console.print("[bold red]Removed keys:[/]")
            for k, v in diffs["removed"].items():
                console.print(f"  [red]- {k}: {v}[/]")
        if diffs["changed"]:
            console.print("[bold yellow]Changed keys:[/]")
            for k, v in diffs["changed"].items():
                console.print(f"  [yellow]~ {k}: {v['from']} -> {v['to']}[/]")
    else:
        print_success("JSON inputs are identical")


@app.command()
def query(
    ctx: typer.Context,
    key: Annotated[str, typer.Argument(help="Dot-notation key path.")],
    file: Annotated[str | None, typer.Option("--file", "-f", help="JSON file.")] = None,
) -> None:
    """Query a JSON value by key path."""
    from preonic.services.json_service import JsonService

    obj = get_context(ctx)
    text = _read_input(ctx, file)

    try:
        value = JsonService.query(text, key)
    except (json_mod.JSONDecodeError, KeyError) as exc:
        print_error(str(exc))
        raise typer.Exit(code=1) from exc

    if obj.json_mode:
        console.print(json_mod.dumps({"key": key, "value": value}, indent=2, default=str))
    else:
        console.print(f"[bold cyan]{key}:[/] {json_mod.dumps(value, indent=2, default=str)}")
