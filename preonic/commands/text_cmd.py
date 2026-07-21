"""Text manipulation commands."""

from __future__ import annotations

import json as json_mod
from pathlib import Path
from typing import Annotated

import typer

from preonic.core.context import get_context
from preonic.formatters.output import console, print_error

app = typer.Typer(
    invoke_without_command=True,
    help="Manipulate and transform text.",
)


@app.callback(invoke_without_command=True)
def _main(ctx: typer.Context) -> None:
    if ctx.invoked_subcommand is not None:
        return
    console.print("Use [cyan]'preonic text --help'[/] for available commands.")


def _read_input(ctx: typer.Context, file: str | None = None) -> str:
    """Read text from file or stdin."""
    if file:
        return Path(file).read_text(encoding="utf-8")
    import sys

    if not sys.stdin.isatty():
        return sys.stdin.read()
    print_error("No input. Pipe text or use --file.")
    raise typer.Exit(code=1)


def _output(ctx: typer.Context, result: str | object) -> None:
    """Output the result."""
    obj = get_context(ctx)
    if isinstance(result, str):
        if obj.json_mode:
            console.print(json_mod.dumps({"result": result}, indent=2))
        else:
            console.print(result, end="")
    elif obj.json_mode:
        console.print(json_mod.dumps(result, indent=2, default=str))
    else:
        for k, v in result.items() if isinstance(result, dict) else []:
            console.print(f"[bold cyan]{k}:[/] {v}")


@app.command()
def count(
    ctx: typer.Context,
    file: Annotated[str | None, typer.Option("--file", "-f", help="File to read.")] = None,
) -> None:
    """Count characters, words, lines, and bytes."""
    from preonic.services.text_service import TextService

    obj = get_context(ctx)
    text = _read_input(ctx, file)
    result = TextService.count(text)

    if obj.json_mode:
        console.print(json_mod.dumps(result, indent=2))
    else:
        from rich.table import Table

        table = Table(show_header=False, box=None, padding=(0, 2))
        table.add_column("Measure", style="bold cyan")
        table.add_column("Count")
        table.add_row("Characters", str(result["characters"]))
        table.add_row("Characters (no spaces)", str(result["characters_no_spaces"]))
        table.add_row("Words", str(result["words"]))
        table.add_row("Lines", str(result["lines"]))
        table.add_row("Bytes (UTF-8)", str(result["bytes"]))
        console.print(table)


@app.command()
def sort(
    ctx: typer.Context,
    file: Annotated[str | None, typer.Option("--file", "-f", help="File to read.")] = None,
    reverse: Annotated[bool, typer.Option("--reverse", "-r", help="Reverse sort.")] = False,
    unique: Annotated[bool, typer.Option("--unique", "-u", help="Remove duplicates.")] = False,
    ignore_case: Annotated[
        bool, typer.Option("--ignore-case", "-i", help="Case-insensitive.")
    ] = False,
) -> None:
    """Sort lines of text."""
    from preonic.services.text_service import TextService

    text = _read_input(ctx, file)
    result = TextService.sort_lines(text, reverse=reverse, unique=unique, ignore_case=ignore_case)
    _output(ctx, result)


@app.command()
def unique(
    ctx: typer.Context,
    file: Annotated[str | None, typer.Option("--file", "-f", help="File to read.")] = None,
    ignore_case: Annotated[
        bool, typer.Option("--ignore-case", "-i", help="Case-insensitive.")
    ] = False,
) -> None:
    """Remove duplicate lines, preserving order."""
    from preonic.services.text_service import TextService

    text = _read_input(ctx, file)
    result = TextService.unique_lines(text, ignore_case=ignore_case)
    _output(ctx, result)


@app.command()
def clean(
    ctx: typer.Context,
    file: Annotated[str | None, typer.Option("--file", "-f", help="File to read.")] = None,
) -> None:
    """Normalize whitespace."""
    from preonic.services.text_service import TextService

    text = _read_input(ctx, file)
    result = TextService.clean(text)
    _output(ctx, result)


@app.command()
def lower(
    ctx: typer.Context,
    file: Annotated[str | None, typer.Option("--file", "-f", help="File to read.")] = None,
) -> None:
    """Convert to lowercase."""
    from preonic.services.text_service import TextService

    text = _read_input(ctx, file)
    result = TextService.lower(text)
    _output(ctx, result)


@app.command()
def upper(
    ctx: typer.Context,
    file: Annotated[str | None, typer.Option("--file", "-f", help="File to read.")] = None,
) -> None:
    """Convert to uppercase."""
    from preonic.services.text_service import TextService

    text = _read_input(ctx, file)
    result = TextService.upper(text)
    _output(ctx, result)


@app.command()
def title(
    ctx: typer.Context,
    file: Annotated[str | None, typer.Option("--file", "-f", help="File to read.")] = None,
) -> None:
    """Convert to Title Case."""
    from preonic.services.text_service import TextService

    text = _read_input(ctx, file)
    result = TextService.title(text)
    _output(ctx, result)


@app.command()
def camel(
    ctx: typer.Context,
    text: Annotated[str | None, typer.Argument(help="Text to convert.")] = None,
) -> None:
    """Convert to camelCase."""
    from preonic.services.text_service import TextService

    obj = get_context(ctx)
    input_text = text or _read_input(ctx)
    result = TextService.camel(input_text)
    if obj.json_mode:
        console.print(json_mod.dumps({"result": result}, indent=2))
    else:
        console.print(result)


@app.command()
def snake(
    ctx: typer.Context,
    text: Annotated[str | None, typer.Argument(help="Text to convert.")] = None,
) -> None:
    """Convert to snake_case."""
    from preonic.services.text_service import TextService

    obj = get_context(ctx)
    input_text = text or _read_input(ctx)
    result = TextService.snake(input_text)
    if obj.json_mode:
        console.print(json_mod.dumps({"result": result}, indent=2))
    else:
        console.print(result)


@app.command()
def kebab(
    ctx: typer.Context,
    text: Annotated[str | None, typer.Argument(help="Text to convert.")] = None,
) -> None:
    """Convert to kebab-case."""
    from preonic.services.text_service import TextService

    obj = get_context(ctx)
    input_text = text or _read_input(ctx)
    result = TextService.kebab(input_text)
    if obj.json_mode:
        console.print(json_mod.dumps({"result": result}, indent=2))
    else:
        console.print(result)


@app.command()
def reverse(
    ctx: typer.Context,
    file: Annotated[str | None, typer.Option("--file", "-f", help="File to read.")] = None,
) -> None:
    """Reverse the text."""
    from preonic.services.text_service import TextService

    text = _read_input(ctx, file)
    result = TextService.reverse(text)
    _output(ctx, result)


@app.command()
def trim(
    ctx: typer.Context,
    file: Annotated[str | None, typer.Option("--file", "-f", help="File to read.")] = None,
) -> None:
    """Strip leading and trailing whitespace."""
    from preonic.services.text_service import TextService

    text = _read_input(ctx, file)
    result = TextService.trim(text)
    _output(ctx, result)


@app.command()
def dedupe(
    ctx: typer.Context,
    file: Annotated[str | None, typer.Option("--file", "-f", help="File to read.")] = None,
) -> None:
    """Remove consecutive duplicate lines."""
    from preonic.services.text_service import TextService

    text = _read_input(ctx, file)
    result = TextService.dedupe_lines(text)
    _output(ctx, result)


@app.command()
def wrap(
    ctx: typer.Context,
    text: Annotated[str | None, typer.Argument(help="Text to wrap.")] = None,
    file: Annotated[str | None, typer.Option("--file", "-f", help="File to read.")] = None,
    width: Annotated[int, typer.Option("--width", "-w", help="Wrap width.")] = 80,
) -> None:
    """Wrap text to a given width."""
    import textwrap

    obj = get_context(ctx)
    input_text = text or _read_input(ctx, file)
    result = "\n".join(textwrap.wrap(input_text, width=width))
    if obj.json_mode:
        console.print(json_mod.dumps({"result": result}, indent=2))
    else:
        console.print(result)


@app.command()
def indent(
    ctx: typer.Context,
    text: Annotated[str | None, typer.Argument(help="Text to indent.")] = None,
    file: Annotated[str | None, typer.Option("--file", "-f", help="File to read.")] = None,
    spaces: Annotated[int, typer.Option("--spaces", "-s", help="Number of spaces.")] = 4,
    prefix: Annotated[str | None, typer.Option("--prefix", "-p", help="Prefix string.")] = None,
) -> None:
    """Indent text by N spaces or a prefix string."""
    obj = get_context(ctx)
    input_text = text or _read_input(ctx, file)
    indent_str = prefix if prefix is not None else " " * spaces
    result = "\n".join(indent_str + line for line in input_text.splitlines())
    if obj.json_mode:
        console.print(json_mod.dumps({"result": result}, indent=2))
    else:
        console.print(result)


@app.command()
def dedent(
    ctx: typer.Context,
    text: Annotated[str | None, typer.Argument(help="Text to dedent.")] = None,
    file: Annotated[str | None, typer.Option("--file", "-f", help="File to read.")] = None,
) -> None:
    """Remove common leading whitespace."""
    import textwrap

    obj = get_context(ctx)
    input_text = text or _read_input(ctx, file)
    result = textwrap.dedent(input_text)
    if obj.json_mode:
        console.print(json_mod.dumps({"result": result}, indent=2))
    else:
        console.print(result)


@app.command()
def replace(
    ctx: typer.Context,
    text: Annotated[str | None, typer.Argument(help="Text to search in.")] = None,
    file: Annotated[str | None, typer.Option("--file", "-f", help="File to read.")] = None,
    find: Annotated[str, typer.Argument(help="String or pattern to find.")] = "",
    replacement: Annotated[str, typer.Argument(help="Replacement string.")] = "",
    regex: Annotated[bool, typer.Option("--regex", "-r", help="Use regex.")] = False,
) -> None:
    """Find and replace text, with optional regex."""
    import re

    obj = get_context(ctx)
    input_text = text or _read_input(ctx, file)
    if regex:
        result = re.sub(find, replacement, input_text)
    else:
        result = input_text.replace(find, replacement)
    if obj.json_mode:
        console.print(json_mod.dumps({"result": result}, indent=2))
    else:
        console.print(result)
