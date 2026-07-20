"""Encode commands — base64, URL, hex encoding."""

from __future__ import annotations

import json
from typing import Annotated
from urllib.parse import quote

import typer

from preonic.core.context import get_context
from preonic.formatters.output import console

app = typer.Typer(
    name="encode",
    help="Encode text to base64, URL-encoded, or hex formats.",
    no_args_is_help=True,
    callback=lambda: None,
)


@app.callback(invoke_without_command=True)
def _main(ctx: typer.Context) -> None:
    if ctx.invoked_subcommand is not None:
        return
    console.print("Use [cyan]'preonic encode --help'[/] for available commands.")


@app.command()
def base64(
    ctx: typer.Context,
    text: Annotated[str, typer.Argument(help="Text to encode.")],
) -> None:
    """Encode text to Base64."""
    import base64 as _base64

    obj = get_context(ctx)
    encoded = _base64.b64encode(text.encode("utf-8")).decode("ascii")

    data = {
        "encoded": encoded,
        "algorithm": "base64",
        "input": text,
        "length": len(encoded),
    }

    if obj.json_mode:
        console.print(json.dumps(data, indent=2))
        return

    from rich.table import Table

    table = Table(show_header=False, box=None, padding=(0, 2))
    table.add_column("Property", style="bold cyan")
    table.add_column("Value")

    table.add_row("Input", text)
    table.add_row("Base64", encoded)
    table.add_row("Length", f"{len(encoded)} characters")

    console.print(table)


@app.command()
def url(
    ctx: typer.Context,
    text: Annotated[str, typer.Argument(help="Text to URL-encode.")],
) -> None:
    """URL-encode text."""
    obj = get_context(ctx)
    encoded = quote(text, safe="")

    data = {
        "encoded": encoded,
        "algorithm": "url",
        "input": text,
        "length": len(encoded),
    }

    if obj.json_mode:
        console.print(json.dumps(data, indent=2))
        return

    from rich.table import Table

    table = Table(show_header=False, box=None, padding=(0, 2))
    table.add_column("Property", style="bold cyan")
    table.add_column("Value")

    table.add_row("Input", text)
    table.add_row("URL Encoded", encoded)
    table.add_row("Length", f"{len(encoded)} characters")

    console.print(table)


@app.command(name="hex")
def hex_encode(
    ctx: typer.Context,
    text: Annotated[str, typer.Argument(help="Text to hex-encode.")],
) -> None:
    """Encode text to hexadecimal."""
    obj = get_context(ctx)
    encoded = text.encode("utf-8").hex()

    data = {
        "encoded": encoded,
        "algorithm": "hex",
        "input": text,
        "length": len(encoded),
    }

    if obj.json_mode:
        console.print(json.dumps(data, indent=2))
        return

    from rich.table import Table

    table = Table(show_header=False, box=None, padding=(0, 2))
    table.add_column("Property", style="bold cyan")
    table.add_column("Value")

    table.add_row("Input", text)
    table.add_row("Hex", encoded)
    table.add_row("Length", f"{len(encoded)} hex characters")

    console.print(table)
