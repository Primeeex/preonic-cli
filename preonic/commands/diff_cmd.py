"""Diff commands — compare text, JSON files, and directories."""

from __future__ import annotations

import difflib
import json
from pathlib import Path
from typing import Annotated

import typer

from preonic.core.context import get_context
from preonic.formatters.output import console, print_error, print_info

app = typer.Typer(
    name="diff",
    help="Compare text, JSON files, and directories.",
    no_args_is_help=True,
    callback=lambda: None,
)


@app.callback(invoke_without_command=True)
def _main(ctx: typer.Context) -> None:
    if ctx.invoked_subcommand is not None:
        return
    console.print("Use [cyan]'preonic diff --help'[/] for available commands.")


@app.command()
def text(
    ctx: typer.Context,
    text_a: Annotated[str, typer.Argument(help="First text string.")],
    text_b: Annotated[str, typer.Argument(help="Second text string.")],
) -> None:
    """Diff two text strings."""
    obj = get_context(ctx)

    lines_a = text_a.splitlines(keepends=True)
    lines_b = text_b.splitlines(keepends=True)

    diff = list(difflib.unified_diff(lines_a, lines_b, lineterm=""))
    unified = "".join(diff)

    data = {
        "text_a": text_a,
        "text_b": text_b,
        "diff": unified,
        "has_changes": bool(diff),
        "line_count": len(diff),
    }

    if obj.json_mode:
        console.print(json.dumps(data, indent=2))
        return

    if not diff:
        print_info("No differences found.")
        return

    console.print(unified)


@app.command(name="json")
def json_diff(
    ctx: typer.Context,
    file_a: Annotated[str, typer.Argument(help="First JSON file path.")],
    file_b: Annotated[str, typer.Argument(help="Second JSON file path.")],
) -> None:
    """Diff two JSON files."""
    obj = get_context(ctx)
    path_a = Path(file_a)
    path_b = Path(file_b)

    if not path_a.is_file():
        print_error(f"File not found: {file_a}")
        raise typer.Exit(code=1)
    if not path_b.is_file():
        print_error(f"File not found: {file_b}")
        raise typer.Exit(code=1)

    try:
        data_a = json.loads(path_a.read_text())
        data_b = json.loads(path_b.read_text())
    except json.JSONDecodeError as exc:
        print_error(f"Invalid JSON: {exc}")
        raise typer.Exit(code=1) from exc

    text_a = json.dumps(data_a, indent=2, sort_keys=True).splitlines(keepends=True)
    text_b = json.dumps(data_b, indent=2, sort_keys=True).splitlines(keepends=True)

    diff = list(
        difflib.unified_diff(
            text_a,
            text_b,
            fromfile=str(path_a),
            tofile=str(path_b),
            lineterm="",
        )
    )
    unified = "".join(diff)

    result = {
        "file_a": str(path_a.resolve()),
        "file_b": str(path_b.resolve()),
        "diff": unified,
        "has_changes": bool(diff),
        "line_count": len(diff),
    }

    if obj.json_mode:
        console.print(json.dumps(result, indent=2))
        return

    if not diff:
        print_info("Files are identical.")
        return

    console.print(unified)


@app.command()
def directory(
    ctx: typer.Context,
    dir_a: Annotated[str, typer.Argument(help="First directory path.")],
    dir_b: Annotated[str, typer.Argument(help="Second directory path.")],
) -> None:
    """Diff two directories (file names and structure)."""
    obj = get_context(ctx)
    path_a = Path(dir_a)
    path_b = Path(dir_b)

    if not path_a.is_dir():
        print_error(f"Not a directory: {dir_a}")
        raise typer.Exit(code=1)
    if not path_b.is_dir():
        print_error(f"Not a directory: {dir_b}")
        raise typer.Exit(code=1)

    files_a = sorted(str(f.relative_to(path_a)) for f in path_a.rglob("*") if f.is_file())
    files_b = sorted(str(f.relative_to(path_b)) for f in path_b.rglob("*") if f.is_file())

    set_a = set(files_a)
    set_b = set(files_b)

    only_a = sorted(set_a - set_b)
    only_b = sorted(set_b - set_a)
    common = sorted(set_a & set_b)

    identical = 0
    modified = []
    for f in common:
        fa = path_a / f
        fb = path_b / f
        if fa.read_bytes() == fb.read_bytes():
            identical += 1
        else:
            modified.append(f)

    data = {
        "directory_a": str(path_a.resolve()),
        "directory_b": str(path_b.resolve()),
        "only_in_a": only_a,
        "only_in_b": only_b,
        "modified": modified,
        "identical": identical,
        "summary": {
            "only_in_a_count": len(only_a),
            "only_in_b_count": len(only_b),
            "modified_count": len(modified),
            "identical_count": identical,
        },
    }

    if obj.json_mode:
        console.print(json.dumps(data, indent=2))
        return

    from rich.table import Table

    table = Table(box=None, padding=(0, 2))
    table.add_column("Status", style="bold")
    table.add_column("File")

    for f in only_a:
        table.add_row("[red]ONLY IN A[/]", f)
    for f in only_b:
        table.add_row("[green]ONLY IN B[/]", f)
    for f in modified:
        table.add_row("[yellow]MODIFIED[/]", f)

    if not only_a and not only_b and not modified:
        print_info("Directories are identical.")
        return

    console.print(table)
    print_info(
        f"A-only: {len(only_a)}, B-only: {len(only_b)}, "
        f"Modified: {len(modified)}, Identical: {identical}"
    )
