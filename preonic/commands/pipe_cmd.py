"""JSON pipeline transformer."""

from __future__ import annotations

import json as json_mod
import sys
from typing import Annotated, Any

import typer

from preonic.core.context import get_context
from preonic.formatters.output import print_error

app = typer.Typer(
    invoke_without_command=True,
    help="Pipe and transform JSON data through filters.",
)


def _read_stdin() -> Any:
    """Read and parse JSON from stdin."""
    if sys.stdin.isatty():
        print_error("No input. Pipe JSON data to stdin.")
        raise typer.Exit(code=1)

    raw = sys.stdin.read()
    try:
        return json_mod.loads(raw)
    except json_mod.JSONDecodeError as exc:
        print_error(f"Invalid JSON: {exc}")
        raise typer.Exit(code=1) from exc


def _resolve_path(data: Any, path: str) -> Any:
    """Resolve a jq-style field path like .foo.bar[0].baz."""
    if not path or path == ".":
        return data

    current = data
    tokens = _tokenize_path(path)

    for token in tokens:
        if isinstance(current, dict):
            if token not in current:
                print_error(f"Key not found: {token}")
                raise typer.Exit(code=1)
            current = current[token]
        elif isinstance(current, list):
            try:
                idx = int(token)
            except ValueError:
                print_error(f"Invalid array index: {token}")
                raise typer.Exit(code=1) from None
            if idx < 0 or idx >= len(current):
                print_error(f"Array index out of range: {idx}")
                raise typer.Exit(code=1)
            current = current[idx]
        else:
            print_error(f"Cannot traverse into {type(current).__name__}")
            raise typer.Exit(code=1)

    return current


def _tokenize_path(path: str) -> list[str]:
    """Split a .foo.bar[0].baz path into tokens."""
    tokens: list[str] = []
    current = ""
    for char in path:
        if char == ".":
            if current:
                tokens.append(current)
            current = ""
        elif char in ("[", "]"):
            if current:
                tokens.append(current)
                current = ""
        else:
            current += char
    if current:
        tokens.append(current)
    return tokens


def _flatten_list(items: list[Any]) -> list[Any]:
    """Recursively flatten nested lists."""
    result: list[Any] = []
    for item in items:
        if isinstance(item, list):
            result.extend(_flatten_list(item))
        else:
            result.append(item)
    return result


@app.command()
def transform(
    ctx: typer.Context,
    expression: Annotated[
        str | None, typer.Argument(help="Unused; options define the transform.")
    ] = None,
    field: Annotated[
        str | None, typer.Option("--field", "-f", help="Extract a field by dot path.")
    ] = None,
    filter_expr: Annotated[
        str | None,
        typer.Option("--filter", help="Filter array items (Python expression with 'item')."),
    ] = None,
    map_expr: Annotated[
        str | None,
        typer.Option("--map", "-m", help="Map array items (Python expression with 'item')."),
    ] = None,
    sort_field: Annotated[
        str | None, typer.Option("--sort", "-s", help="Sort array by field name.")
    ] = None,
    unique_field: Annotated[
        str | None, typer.Option("--unique", "-u", help="Deduplicate array by field.")
    ] = None,
    limit: Annotated[int | None, typer.Option("--limit", "-l", help="Take first N items.")] = None,
    count: Annotated[bool, typer.Option("--count", "-c", help="Count items.")] = False,
    flatten: Annotated[bool, typer.Option("--flatten", help="Flatten nested arrays.")] = False,
) -> None:
    """Transform JSON data from stdin using pipeline operations."""
    get_context(ctx)
    data = _read_stdin()

    if field is not None:
        data = _resolve_path(data, field)

    if filter_expr is not None:
        if not isinstance(data, list):
            print_error("--filter requires a JSON array.")
            raise typer.Exit(code=1)
        data = [item for item in data if eval(filter_expr, {"item": item})]

    if map_expr is not None:
        if not isinstance(data, list):
            print_error("--map requires a JSON array.")
            raise typer.Exit(code=1)
        data = [eval(map_expr, {"item": item}) for item in data]

    if sort_field is not None:
        if not isinstance(data, list):
            print_error("--sort requires a JSON array.")
            raise typer.Exit(code=1)
        try:
            data = sorted(data, key=lambda x: x[sort_field] if isinstance(x, dict) else x)
        except (KeyError, TypeError) as exc:
            print_error(f"Sort failed: {exc}")
            raise typer.Exit(code=1) from exc

    if unique_field is not None:
        if not isinstance(data, list):
            print_error("--unique requires a JSON array.")
            raise typer.Exit(code=1)
        seen: set[str] = set()
        unique_items: list[Any] = []
        for item in data:
            key_val = item.get(unique_field) if isinstance(item, dict) else item
            key_str = json_mod.dumps(key_val, sort_keys=True, default=str)
            if key_str not in seen:
                seen.add(key_str)
                unique_items.append(item)
        data = unique_items

    if flatten:
        if not isinstance(data, list):
            print_error("--flatten requires a JSON array.")
            raise typer.Exit(code=1)
        data = _flatten_list(data)

    if limit is not None:
        if not isinstance(data, list):
            print_error("--limit requires a JSON array.")
            raise typer.Exit(code=1)
        data = data[:limit]

    if count:
        if isinstance(data, list):
            result: Any = len(data)
        elif isinstance(data, dict):
            result = len(data)
        else:
            result = 1
        typer.echo(json_mod.dumps(result))
        return

    typer.echo(json_mod.dumps(data, indent=2, default=str))


@app.command()
def jq(
    ctx: typer.Context,
    expression: Annotated[str, typer.Argument(help="Field path, e.g. .foo.bar[0].baz")],
) -> None:
    """Simple jq-like field extraction from JSON on stdin."""
    get_context(ctx)
    data = _read_stdin()
    result = _resolve_path(data, expression)
    typer.echo(json_mod.dumps(result, indent=2, default=str))
