"""Hash commands — hash text, hash files, verify hashes."""

from __future__ import annotations

import hashlib
import json
from typing import Annotated

import typer

from preonic.core.context import get_context
from preonic.formatters.output import console, print_error, print_success

app = typer.Typer(
    name="hash",
    help="Hash text and files, verify hash checksums.",
    no_args_is_help=True,
    callback=lambda: None,
)


@app.callback(invoke_without_command=True)
def _main(ctx: typer.Context) -> None:
    if ctx.invoked_subcommand is not None:
        return
    console.print("Use [cyan]'preonic hash --help'[/] for available commands.")


def _available_algorithms() -> list[str]:
    return sorted(hashlib.algorithms_available)


@app.command()
def text(
    ctx: typer.Context,
    input_text: Annotated[str, typer.Argument(help="Text to hash.")],
    algorithm: Annotated[
        str, typer.Option("--algo", "-a", help="Hash algorithm (sha256, md5, etc).")
    ] = "sha256",
) -> None:
    """Hash a text string."""
    obj = get_context(ctx)
    algo = algorithm.lower()

    if algo not in hashlib.algorithms_available:
        print_error(f"Unknown algorithm: {algo}. Available: {', '.join(_available_algorithms())}")
        raise typer.Exit(code=1)

    h = hashlib.new(algo)
    h.update(input_text.encode("utf-8"))
    digest = h.hexdigest()

    data = {
        "hash": digest,
        "algorithm": algo,
        "input": input_text,
        "length": len(digest),
    }

    if obj.json_mode:
        console.print(json.dumps(data, indent=2))
        return

    from rich.table import Table

    table = Table(show_header=False, box=None, padding=(0, 2))
    table.add_column("Property", style="bold cyan")
    table.add_column("Value")

    table.add_row("Algorithm", algo.upper())
    table.add_row("Hash", digest)
    table.add_row("Length", f"{len(digest)} hex characters")

    console.print(table)


@app.command()
def file(
    ctx: typer.Context,
    filepath: Annotated[str, typer.Argument(help="Path to the file to hash.")],
    algorithm: Annotated[
        str, typer.Option("--algo", "-a", help="Hash algorithm (sha256, md5, etc).")
    ] = "sha256",
) -> None:
    """Compute hash of a file."""
    from pathlib import Path

    obj = get_context(ctx)
    path = Path(filepath)

    if not path.is_file():
        print_error(f"File not found: {filepath}")
        raise typer.Exit(code=1)

    algo = algorithm.lower()
    if algo not in hashlib.algorithms_available:
        print_error(f"Unknown algorithm: {algo}. Available: {', '.join(_available_algorithms())}")
        raise typer.Exit(code=1)

    h = hashlib.new(algo)
    with open(path, "rb") as f:
        while chunk := f.read(8192):
            h.update(chunk)
    digest = h.hexdigest()

    data = {
        "hash": digest,
        "algorithm": algo,
        "file": str(path.resolve()),
        "size_bytes": path.stat().st_size,
        "length": len(digest),
    }

    if obj.json_mode:
        console.print(json.dumps(data, indent=2))
        return

    from rich.table import Table

    table = Table(show_header=False, box=None, padding=(0, 2))
    table.add_column("Property", style="bold cyan")
    table.add_column("Value")

    table.add_row("File", str(path.name))
    table.add_row("Algorithm", algo.upper())
    table.add_row("Hash", digest)
    table.add_row("Size", f"{path.stat().st_size:,} bytes")

    console.print(table)


@app.command()
def verify(
    ctx: typer.Context,
    filepath: Annotated[str, typer.Argument(help="Path to the file to verify.")],
    expected_hash: Annotated[str, typer.Argument(help="Expected hash value.")],
    algorithm: Annotated[
        str, typer.Option("--algo", "-a", help="Hash algorithm (sha256, md5, etc).")
    ] = "sha256",
) -> None:
    """Verify a file matches an expected hash."""
    from pathlib import Path

    obj = get_context(ctx)
    path = Path(filepath)

    if not path.is_file():
        print_error(f"File not found: {filepath}")
        raise typer.Exit(code=1)

    algo = algorithm.lower()
    if algo not in hashlib.algorithms_available:
        print_error(f"Unknown algorithm: {algo}. Available: {', '.join(_available_algorithms())}")
        raise typer.Exit(code=1)

    h = hashlib.new(algo)
    with open(path, "rb") as f:
        while chunk := f.read(8192):
            h.update(chunk)
    actual = h.hexdigest()
    match = actual.lower() == expected_hash.lower()

    data = {
        "match": match,
        "expected": expected_hash,
        "actual": actual,
        "algorithm": algo,
        "file": str(path.resolve()),
    }

    if obj.json_mode:
        console.print(json.dumps(data, indent=2))
        return

    if match:
        print_success(f"Hash matches: {actual}")
    else:
        print_error(f"Hash mismatch!\n  Expected: {expected_hash}\n  Actual:   {actual}")
        raise typer.Exit(code=1)
