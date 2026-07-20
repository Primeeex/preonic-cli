"""Decode commands — base64, URL, hex decoding."""

from __future__ import annotations

import json
from typing import Annotated
from urllib.parse import unquote

import typer

from preonic.core.context import get_context
from preonic.formatters.output import console, print_error

app = typer.Typer(
    name="decode",
    help="Decode base64, URL-encoded, or hex strings.",
    no_args_is_help=True,
    callback=lambda: None,
)


@app.callback(invoke_without_command=True)
def _main(ctx: typer.Context) -> None:
    if ctx.invoked_subcommand is not None:
        return
    console.print("Use [cyan]'preonic decode --help'[/] for available commands.")


@app.command()
def base64(
    ctx: typer.Context,
    text: Annotated[str, typer.Argument(help="Base64 string to decode.")],
) -> None:
    """Decode a Base64 string."""
    import base64 as _base64

    obj = get_context(ctx)

    try:
        decoded = _base64.b64decode(text).decode("utf-8")
    except Exception as exc:
        print_error(f"Invalid Base64 input: {exc}")
        raise typer.Exit(code=1) from exc

    data = {
        "decoded": decoded,
        "algorithm": "base64",
        "input": text,
        "length": len(decoded),
    }

    if obj.json_mode:
        console.print(json.dumps(data, indent=2))
        return

    from rich.table import Table

    table = Table(show_header=False, box=None, padding=(0, 2))
    table.add_column("Property", style="bold cyan")
    table.add_column("Value")

    table.add_row("Input", text)
    table.add_row("Decoded", decoded)
    table.add_row("Length", f"{len(decoded)} characters")

    console.print(table)


@app.command()
def url(
    ctx: typer.Context,
    text: Annotated[str, typer.Argument(help="URL-encoded string to decode.")],
) -> None:
    """Decode a URL-encoded string."""
    obj = get_context(ctx)
    decoded = unquote(text)

    data = {
        "decoded": decoded,
        "algorithm": "url",
        "input": text,
        "length": len(decoded),
    }

    if obj.json_mode:
        console.print(json.dumps(data, indent=2))
        return

    from rich.table import Table

    table = Table(show_header=False, box=None, padding=(0, 2))
    table.add_column("Property", style="bold cyan")
    table.add_column("Value")

    table.add_row("Input", text)
    table.add_row("Decoded", decoded)
    table.add_row("Length", f"{len(decoded)} characters")

    console.print(table)


@app.command(name="hex")
def hex_decode(
    ctx: typer.Context,
    text: Annotated[str, typer.Argument(help="Hex string to decode.")],
) -> None:
    """Decode a hexadecimal string."""
    obj = get_context(ctx)

    try:
        decoded = bytes.fromhex(text).decode("utf-8")
    except (ValueError, UnicodeDecodeError) as exc:
        print_error(f"Invalid hex input: {exc}")
        raise typer.Exit(code=1) from exc

    data = {
        "decoded": decoded,
        "algorithm": "hex",
        "input": text,
        "length": len(decoded),
    }

    if obj.json_mode:
        console.print(json.dumps(data, indent=2))
        return

    from rich.table import Table

    table = Table(show_header=False, box=None, padding=(0, 2))
    table.add_column("Property", style="bold cyan")
    table.add_column("Value")

    table.add_row("Input", text)
    table.add_row("Decoded", decoded)
    table.add_row("Length", f"{len(decoded)} characters")

    console.print(table)
