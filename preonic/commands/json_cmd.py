"""JSON manipulation commands."""

from __future__ import annotations

import json as json_mod
from pathlib import Path
from typing import Annotated, Any

import typer

from preonic.core.context import get_context
from preonic.formatters.output import console, print_error, print_success

app = typer.Typer(
    invoke_without_command=True,
    help="Manipulate JSON data.",
)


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
    key: Annotated[
        str, typer.Argument(help="Dot-notation key path (supports [index] and [*] wildcards).")
    ],
    file: Annotated[str | None, typer.Option("--file", "-f", help="JSON file.")] = None,
) -> None:
    """Query a JSON value by key path with wildcard support."""
    from preonic.services.json_service import JsonService

    obj = get_context(ctx)
    text = _read_input(ctx, file)

    try:
        value = JsonService.query(text, key)
    except (json_mod.JSONDecodeError, KeyError, IndexError, TypeError) as exc:
        print_error(str(exc))
        raise typer.Exit(code=1) from exc

    if obj.json_mode:
        console.print(json_mod.dumps({"key": key, "value": value}, indent=2, default=str))
    else:
        console.print(f"[bold cyan]{key}:[/] {json_mod.dumps(value, indent=2, default=str)}")


def _deep_merge(base: dict[str, Any], override: dict[str, Any]) -> dict[str, Any]:
    """Recursively merge *override* into *base* (mutates base)."""
    for key, value in override.items():
        if key in base and isinstance(base[key], dict) and isinstance(value, dict):
            _deep_merge(base[key], value)
        elif key in base and isinstance(base[key], list) and isinstance(value, list):
            base[key].extend(value)
        else:
            base[key] = value
    return base


@app.command()
def merge(
    ctx: typer.Context,
    files: Annotated[list[str], typer.Argument(help="JSON files to merge (in order).")],
    output: Annotated[str | None, typer.Option("--output", "-o", help="Output file path.")] = None,
    overwrite: Annotated[
        bool, typer.Option("--overwrite", help="Overwrite existing output file.")
    ] = False,
) -> None:
    """Merge multiple JSON files (arrays concatenate, dicts deep-merge)."""
    obj = get_context(ctx)

    if len(files) < 2:
        print_error("At least two files are required for merging.")
        raise typer.Exit(code=1)

    merged: object = None
    for filepath in files:
        p = Path(filepath)
        if not p.is_file():
            print_error(f"File not found: {filepath}")
            raise typer.Exit(code=1)
        try:
            data = json_mod.loads(p.read_text(encoding="utf-8"))
        except json_mod.JSONDecodeError as exc:
            print_error(f"Invalid JSON in {filepath}: {exc}")
            raise typer.Exit(code=1) from exc

        if merged is None:
            merged = data
        elif isinstance(merged, dict) and isinstance(data, dict):
            _deep_merge(merged, data)
        elif isinstance(merged, list) and isinstance(data, list):
            merged.extend(data)
        else:
            print_error(
                f"Cannot merge incompatible types: {type(merged).__name__} + {type(data).__name__}"
            )
            raise typer.Exit(code=1)

    result_str = json_mod.dumps(merged, indent=2, default=str)

    if output:
        out_path = Path(output)
        if out_path.exists() and not overwrite:
            print_error(f"Output file exists: {output}. Use --overwrite.")
            raise typer.Exit(code=1)
        try:
            out_path.write_text(result_str + "\n", encoding="utf-8")
        except OSError as exc:
            print_error(f"Failed to write output: {exc}")
            raise typer.Exit(code=1) from exc

        if obj.json_mode:
            console.print(
                json_mod.dumps({"merged": True, "output": str(out_path.resolve())}, indent=2)
            )
        else:
            print_success(f"Merged {len(files)} files -> {out_path}")
    else:
        console.print(result_str)


@app.command()
def flatten(
    ctx: typer.Context,
    file: Annotated[str | None, typer.Option("--file", "-f", help="JSON file to read.")] = None,
    separator: Annotated[str, typer.Option("--separator", "-s", help="Key separator.")] = ".",
    json_out: Annotated[bool, typer.Option("--json", "-j", help="Output raw JSON.")] = False,
) -> None:
    """Flatten a nested JSON object into dot-notation keys."""
    obj = get_context(ctx)
    text = _read_input(ctx, file)

    try:
        data = json_mod.loads(text)
    except json_mod.JSONDecodeError as exc:
        print_error(f"Invalid JSON: {exc}")
        raise typer.Exit(code=1) from exc

    if not isinstance(data, dict):
        print_error("Input must be a JSON object.")
        raise typer.Exit(code=1)

    def _flatten(obj: Any, prefix: str = "") -> dict[str, Any]:
        items: dict[str, Any] = {}
        for key, value in obj.items():
            new_key = f"{prefix}{separator}{key}" if prefix else key
            if isinstance(value, dict):
                items.update(_flatten(value, new_key))
            else:
                items[new_key] = value
        return items

    result = _flatten(data)

    if obj.json_mode or json_out:
        console.print(json_mod.dumps(result, indent=2, default=str))
    else:
        for key, value in result.items():
            console.print(f"[bold cyan]{key}:[/] {json_mod.dumps(value, default=str)}")


@app.command()
def unflatten(
    ctx: typer.Context,
    file: Annotated[str | None, typer.Option("--file", "-f", help="JSON file to read.")] = None,
    separator: Annotated[str, typer.Option("--separator", "-s", help="Key separator.")] = ".",
    json_out: Annotated[bool, typer.Option("--json", "-j", help="Output raw JSON.")] = False,
) -> None:
    """Convert dot-notation keys back to nested JSON."""
    obj = get_context(ctx)
    text = _read_input(ctx, file)

    try:
        data = json_mod.loads(text)
    except json_mod.JSONDecodeError as exc:
        print_error(f"Invalid JSON: {exc}")
        raise typer.Exit(code=1) from exc

    if not isinstance(data, dict):
        print_error("Input must be a JSON object.")
        raise typer.Exit(code=1)

    result: dict[str, Any] = {}
    for flat_key, value in data.items():
        keys = flat_key.split(separator)
        current = result
        for part in keys[:-1]:
            current = current.setdefault(part, {})
        current[keys[-1]] = value

    if obj.json_mode or json_out:
        console.print(json_mod.dumps(result, indent=2, default=str))
    else:
        console.print(json_mod.dumps(result, indent=2, default=str))


@app.command()
def repair(
    ctx: typer.Context,
    file: Annotated[str | None, typer.Option("--file", "-f", help="JSON file to repair.")] = None,
    write: Annotated[
        bool, typer.Option("--write", "-w", help="Write repaired JSON back to the file.")
    ] = False,
) -> None:
    """Attempt to repair malformed JSON (trailing commas, missing quotes, etc.)."""
    import re

    obj = get_context(ctx)
    text = _read_input(ctx, file)

    try:
        json_mod.loads(text)
        if obj.json_mode:
            console.print(json_mod.dumps({"repaired": False, "valid": True}, indent=2))
        else:
            print_success("JSON is already valid.")
        return
    except json_mod.JSONDecodeError:
        pass

    repaired = text

    repaired = re.sub(r",\s*([}\]])", r"\1", repaired)

    repaired = re.sub(r"'([^']*?)'", r'"\1"', repaired)

    repaired = re.sub(
        r"(?<=[{,\n])\s*(\w+)\s*:",
        r' "\1":',
        repaired,
    )

    try:
        parsed = json_mod.loads(repaired)
    except json_mod.JSONDecodeError:
        print_error("Unable to repair JSON automatically.")
        raise typer.Exit(code=1) from None

    result_str = json_mod.dumps(parsed, indent=2, ensure_ascii=False) + "\n"

    if write and file:
        out_path = Path(file)
        out_path.write_text(result_str, encoding="utf-8")

    if obj.json_mode:
        console.print(
            json_mod.dumps(
                {"repaired": True, "valid": True, "output": result_str},
                indent=2,
            )
        )
    else:
        print_success("Repaired JSON:")
        console.print(result_str, end="")
