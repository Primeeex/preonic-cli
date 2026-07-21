"""Hash commands — hash text, hash files, verify hashes, hash directories."""

from __future__ import annotations

import hashlib
import json
import time
from typing import Annotated

import typer

from preonic.core.context import get_context
from preonic.formatters.output import console, print_error, print_info, print_success

app = typer.Typer(
    name="hash",
    help="Hash text and files, verify hash checksums, hash directories.",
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


@app.command()
def directory(
    ctx: typer.Context,
    path: Annotated[str, typer.Argument(help="Directory path to hash.")],
    algorithm: Annotated[
        str, typer.Option("--algo", "-a", help="Hash algorithm (sha256, md5, etc).")
    ] = "sha256",
    progress: Annotated[bool, typer.Option("--progress", help="Show progress indicator.")] = False,
) -> None:
    """Hash every file in a directory recursively."""
    from pathlib import Path

    obj = get_context(ctx)
    dir_path = Path(path)

    if not dir_path.is_dir():
        print_error(f"Directory not found: {path}")
        raise typer.Exit(code=1)

    algo = algorithm.lower()
    if algo not in hashlib.algorithms_available:
        print_error(f"Unknown algorithm: {algo}. Available: {', '.join(_available_algorithms())}")
        raise typer.Exit(code=1)

    files = [f for f in dir_path.rglob("*") if f.is_file()]
    if not files:
        print_info("No files found in directory.")
        return

    results: list[dict[str, str | int]] = []
    start_time = time.time()

    try:
        if progress:
            from rich.progress import Progress

            with Progress() as prog:
                task = prog.add_task("Hashing files...", total=len(files))
                for file_path in files:
                    h = hashlib.new(algo)
                    try:
                        with open(file_path, "rb") as f:
                            while chunk := f.read(8192):
                                h.update(chunk)
                        results.append(
                            {
                                "file": str(file_path.relative_to(dir_path)),
                                "hash": h.hexdigest(),
                                "size": file_path.stat().st_size,
                            }
                        )
                    except OSError as e:
                        results.append(
                            {
                                "file": str(file_path.relative_to(dir_path)),
                                "hash": f"ERROR: {e}",
                                "size": 0,
                            }
                        )
                    prog.update(task, advance=1)
        else:
            for file_path in files:
                h = hashlib.new(algo)
                try:
                    with open(file_path, "rb") as f:
                        while chunk := f.read(8192):
                            h.update(chunk)
                    results.append(
                        {
                            "file": str(file_path.relative_to(dir_path)),
                            "hash": h.hexdigest(),
                            "size": file_path.stat().st_size,
                        }
                    )
                except OSError as e:
                    results.append(
                        {
                            "file": str(file_path.relative_to(dir_path)),
                            "hash": f"ERROR: {e}",
                            "size": 0,
                        }
                    )
    except KeyboardInterrupt:
        print_error("Interrupted")
        raise typer.Exit(code=1) from None

    elapsed = time.time() - start_time
    total_size = sum(r["size"] for r in results if isinstance(r["size"], int))

    if obj.json_mode:
        console.print(
            json.dumps(
                {
                    "algorithm": algo,
                    "directory": str(dir_path.resolve()),
                    "files": results,
                    "file_count": len(results),
                    "total_size": total_size,
                    "elapsed_seconds": round(elapsed, 3),
                },
                indent=2,
            )
        )
        return

    from rich.table import Table

    table = Table(box=None, padding=(0, 2))
    table.add_column("File", style="bold")
    table.add_column("Hash", style="cyan")

    for r in results:
        table.add_row(str(r["file"]), str(r["hash"]))

    console.print(table)
    print_info(f"Hashed {len(results)} file(s) with {algo.upper()} in {elapsed:.2f}s")
