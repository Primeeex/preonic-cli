"""File management commands."""

from __future__ import annotations

import json as json_mod
from typing import Annotated

import typer

from preonic.core.context import get_context
from preonic.formatters.output import console, print_error, print_success

app = typer.Typer(
    invoke_without_command=True,
    help="File management: copy, move, delete, inspect files.",
)


@app.callback(invoke_without_command=True)
def _main(ctx: typer.Context) -> None:
    if ctx.invoked_subcommand is not None:
        return
    console.print("Use [cyan]'preonic file --help'[/] for available commands.")


# ── helpers ──────────────────────────────────────────────────────────


def _format_bytes(size: int | float) -> str:
    """Human-readable byte count."""
    for unit in ("B", "KiB", "MiB", "GiB", "TiB"):
        if abs(size) < 1024:
            return f"{size:.1f} {unit}" if unit != "B" else f"{int(size)} B"
        size /= 1024
    return f"{size:.1f} PiB"


def _print_kv_table(title: str, rows: list[tuple[str, str]]) -> None:
    from rich.table import Table

    table = Table(title=title, show_header=False, box=None, padding=(0, 2))
    table.add_column("Property", style="bold cyan")
    table.add_column("Value")
    for label, value in rows:
        table.add_row(label, value)
    console.print(table)


# ── copy ─────────────────────────────────────────────────────────────


@app.command()
def copy(
    ctx: typer.Context,
    source: Annotated[str, typer.Argument(help="Source file or directory.")],
    dest: Annotated[str, typer.Argument(help="Destination path.")],
    recursive: Annotated[
        bool, typer.Option("--recursive", "-r", help="Copy directories recursively.")
    ] = False,
    overwrite: Annotated[
        bool, typer.Option("--overwrite", help="Overwrite existing destination.")
    ] = False,
    json_mode: Annotated[bool, typer.Option("--json", help="Output as JSON.")] = False,
) -> None:
    """Copy a file or directory."""
    from preonic.services.file_service import FileService

    obj = get_context(ctx)
    use_json = json_mode or obj.json_mode

    try:
        result = FileService.copy(source, dest, recursive=recursive, overwrite=overwrite)
    except Exception as exc:
        print_error(str(exc))
        raise typer.Exit(code=1) from None

    if use_json:
        console.print(json_mod.dumps(result, indent=2))
        return

    _print_kv_table(
        "File Copied",
        [
            ("Source", result["source"]),
            ("Destination", result["destination"]),
            ("Type", result["type"]),
        ],
    )
    print_success(f"Copied to {result['destination']}")


# ── move ─────────────────────────────────────────────────────────────


@app.command()
def move(
    ctx: typer.Context,
    source: Annotated[str, typer.Argument(help="Source file or directory.")],
    dest: Annotated[str, typer.Argument(help="Destination path.")],
    overwrite: Annotated[
        bool, typer.Option("--overwrite", help="Overwrite existing destination.")
    ] = False,
    json_mode: Annotated[bool, typer.Option("--json", help="Output as JSON.")] = False,
) -> None:
    """Move a file or directory."""
    from preonic.services.file_service import FileService

    obj = get_context(ctx)
    use_json = json_mode or obj.json_mode

    try:
        result = FileService.move(source, dest, overwrite=overwrite)
    except Exception as exc:
        print_error(str(exc))
        raise typer.Exit(code=1) from None

    if use_json:
        console.print(json_mod.dumps(result, indent=2))
        return

    _print_kv_table(
        "File Moved",
        [
            ("Source", result["source"]),
            ("Destination", result["destination"]),
            ("Type", result["type"]),
        ],
    )
    print_success(f"Moved to {result['destination']}")


# ── delete ───────────────────────────────────────────────────────────


@app.command()
def delete(
    ctx: typer.Context,
    path: Annotated[str, typer.Argument(help="Path to delete.")],
    recursive: Annotated[
        bool, typer.Option("--recursive", "-r", help="Delete directories recursively.")
    ] = False,
    json_mode: Annotated[bool, typer.Option("--json", help="Output as JSON.")] = False,
) -> None:
    """Delete a file or directory (safe — never follows symlinks)."""
    from preonic.services.file_service import FileService

    obj = get_context(ctx)
    use_json = json_mode or obj.json_mode

    try:
        result = FileService.delete(path, recursive=recursive)
    except Exception as exc:
        print_error(str(exc))
        raise typer.Exit(code=1) from None

    if use_json:
        console.print(json_mod.dumps(result, indent=2))
        return

    _print_kv_table(
        "File Deleted",
        [
            ("Path", result["path"]),
            ("Type", result["type"]),
            ("Recursive", str(result["recursive"])),
        ],
    )
    print_success(f"Deleted {result['path']}")


# ── touch ────────────────────────────────────────────────────────────


@app.command()
def touch(
    ctx: typer.Context,
    path: Annotated[str, typer.Argument(help="File path to create or update.")],
    json_mode: Annotated[bool, typer.Option("--json", help="Output as JSON.")] = False,
) -> None:
    """Create a file or update its timestamps."""
    from preonic.services.file_service import FileService

    obj = get_context(ctx)
    use_json = json_mode or obj.json_mode

    try:
        result = FileService.touch(path)
    except Exception as exc:
        print_error(str(exc))
        raise typer.Exit(code=1) from None

    if use_json:
        console.print(json_mod.dumps(result, indent=2))
        return

    _print_kv_table(
        "File Touched",
        [
            ("Path", result["path"]),
            ("Action", result["action"]),
            ("Size", _format_bytes(result["size"])),
            ("Modified", result["modified"]),
        ],
    )
    print_success(f"{result['action'].capitalize()} {result['path']}")


# ── size ─────────────────────────────────────────────────────────────


@app.command()
def size(
    ctx: typer.Context,
    path: Annotated[str, typer.Argument(help="File or directory path.")],
    json_mode: Annotated[bool, typer.Option("--json", help="Output as JSON.")] = False,
) -> None:
    """Get the size of a file or directory."""
    from preonic.services.file_service import FileService

    obj = get_context(ctx)
    use_json = json_mode or obj.json_mode

    try:
        result = FileService.size(path)
    except Exception as exc:
        print_error(str(exc))
        raise typer.Exit(code=1) from None

    if use_json:
        console.print(json_mod.dumps(result, indent=2))
        return

    rows: list[tuple[str, str]] = [
        ("Path", result["path"]),
        ("Type", result["type"]),
        ("Size", result["size_human"]),
        ("Bytes", f"{result['size_bytes']:,}"),
    ]

    if result["type"] == "directory":
        rows.append(("Files", str(result.get("files", 0))))
        rows.append(("Directories", str(result.get("directories", 0))))

    _print_kv_table("Size", rows)


# ── checksum ─────────────────────────────────────────────────────────


@app.command()
def checksum(
    ctx: typer.Context,
    path: Annotated[str, typer.Argument(help="File to checksum.")],
    algorithm: Annotated[
        str,
        typer.Option(
            "--algorithm",
            "-a",
            help="Hash algorithm: sha256, md5, sha1.",
        ),
    ] = "sha256",
    json_mode: Annotated[bool, typer.Option("--json", help="Output as JSON.")] = False,
) -> None:
    """Compute a checksum (hash) for a file."""
    from preonic.services.file_service import FileService

    obj = get_context(ctx)
    use_json = json_mode or obj.json_mode

    try:
        result = FileService.checksum(path, algorithm=algorithm)
    except Exception as exc:
        print_error(str(exc))
        raise typer.Exit(code=1) from None

    if use_json:
        console.print(json_mod.dumps(result, indent=2))
        return

    _print_kv_table(
        "Checksum",
        [
            ("File", result["file"]),
            ("Algorithm", result["algorithm"].upper()),
            ("Hash", result["hash"]),
            ("Size", result["size_human"]),
        ],
    )


# ── head ─────────────────────────────────────────────────────────────


@app.command()
def head(
    ctx: typer.Context,
    path: Annotated[str, typer.Argument(help="File to read from.")],
    lines: Annotated[int, typer.Option("--lines", "-n", help="Number of lines to show.")] = 10,
    json_mode: Annotated[bool, typer.Option("--json", help="Output as JSON.")] = False,
) -> None:
    """Display the first N lines of a file."""
    from preonic.services.file_service import FileService

    obj = get_context(ctx)
    use_json = json_mode or obj.json_mode

    try:
        result = FileService.head(path, lines=lines)
    except Exception as exc:
        print_error(str(exc))
        raise typer.Exit(code=1) from None

    if use_json:
        console.print(json_mod.dumps(result, indent=2))
        return

    _print_kv_table(
        "Head",
        [
            ("File", result["file"]),
            ("Lines", f"{result['lines_returned']}/{result['lines_requested']}"),
        ],
    )
    console.print(result["content"], highlight=False)


# ── tail ─────────────────────────────────────────────────────────────


@app.command()
def tail(
    ctx: typer.Context,
    path: Annotated[str, typer.Argument(help="File to read from.")],
    lines: Annotated[int, typer.Option("--lines", "-n", help="Number of lines to show.")] = 10,
    json_mode: Annotated[bool, typer.Option("--json", help="Output as JSON.")] = False,
) -> None:
    """Display the last N lines of a file."""
    from preonic.services.file_service import FileService

    obj = get_context(ctx)
    use_json = json_mode or obj.json_mode

    try:
        result = FileService.tail(path, lines=lines)
    except Exception as exc:
        print_error(str(exc))
        raise typer.Exit(code=1) from None

    if use_json:
        console.print(json_mod.dumps(result, indent=2))
        return

    _print_kv_table(
        "Tail",
        [
            ("File", result["file"]),
            (
                "Lines",
                f"{result['lines_returned']}/{result['lines_requested']} "
                f"(total: {result['total_lines']})",
            ),
        ],
    )
    console.print(result["content"], highlight=False)


# ── find ─────────────────────────────────────────────────────────────


@app.command()
def find(
    ctx: typer.Context,
    root: Annotated[str, typer.Argument(help="Root directory to search in.")],
    pattern: Annotated[str, typer.Option("--pattern", "-p", help="Glob pattern to match.")] = "*",
    name_only: Annotated[
        bool, typer.Option("--name-only", help="Match against name only.")
    ] = False,
    json_mode: Annotated[bool, typer.Option("--json", help="Output as JSON.")] = False,
) -> None:
    """Find files matching a glob pattern under a root directory."""
    from preonic.services.file_service import FileService

    obj = get_context(ctx)
    use_json = json_mode or obj.json_mode

    try:
        result = FileService.find(root, pattern, name_only=name_only)
    except Exception as exc:
        print_error(str(exc))
        raise typer.Exit(code=1) from None

    if use_json:
        console.print(json_mod.dumps(result, indent=2))
        return

    if not result["matches"]:
        print_error(f"No matches for '{pattern}' under {result['root']}")
        return

    from rich.table import Table

    table = Table(title=f"Matches for '{pattern}'", show_lines=False)
    table.add_column("Path", style="bold")
    table.add_column("Type")

    for match in result["matches"]:
        table.add_row(
            str(match["path"]),
            "dir" if match["is_dir"] else "file",
        )

    console.print(table)
    print_success(f"Found {result['count']} match(es)")


# ── rename ───────────────────────────────────────────────────────────


@app.command()
def rename(
    ctx: typer.Context,
    source: Annotated[str, typer.Argument(help="Current file name/path.")],
    dest: Annotated[str, typer.Argument(help="New file name/path.")],
    json_mode: Annotated[bool, typer.Option("--json", help="Output as JSON.")] = False,
) -> None:
    """Rename or move a file."""
    from preonic.services.file_service import FileService

    obj = get_context(ctx)
    use_json = json_mode or obj.json_mode

    try:
        result = FileService.rename(source, dest)
    except Exception as exc:
        print_error(str(exc))
        raise typer.Exit(code=1) from None

    if use_json:
        console.print(json_mod.dumps(result, indent=2))
        return

    _print_kv_table(
        "File Renamed",
        [
            ("Source", result["source"]),
            ("Destination", result["destination"]),
        ],
    )
    print_success(f"Renamed to {result['destination']}")


# ── duplicate ────────────────────────────────────────────────────────


@app.command()
def duplicate(
    ctx: typer.Context,
    path: Annotated[str, typer.Argument(help="File to duplicate.")],
    dest: Annotated[str, typer.Argument(help="Destination path.")],
    json_mode: Annotated[bool, typer.Option("--json", help="Output as JSON.")] = False,
) -> None:
    """Copy a file with a different name."""
    from preonic.services.file_service import FileService

    obj = get_context(ctx)
    use_json = json_mode or obj.json_mode

    try:
        result = FileService.duplicate(path, dest)
    except Exception as exc:
        print_error(str(exc))
        raise typer.Exit(code=1) from None

    if use_json:
        console.print(json_mod.dumps(result, indent=2))
        return

    _print_kv_table(
        "File Duplicated",
        [
            ("Source", result["source"]),
            ("Destination", result["destination"]),
            ("Size", result["size_human"]),
        ],
    )
    print_success(f"Duplicated to {result['destination']}")


# ── info ─────────────────────────────────────────────────────────────


@app.command()
def info(
    ctx: typer.Context,
    path: Annotated[str, typer.Argument(help="File or directory path.")],
    json_mode: Annotated[bool, typer.Option("--json", help="Output as JSON.")] = False,
) -> None:
    """Show detailed file or directory information."""
    from preonic.services.file_service import FileService

    obj = get_context(ctx)
    use_json = json_mode or obj.json_mode

    try:
        result = FileService.info(path)
    except Exception as exc:
        print_error(str(exc))
        raise typer.Exit(code=1) from None

    if use_json:
        console.print(json_mod.dumps(result, indent=2))
        return

    from rich.table import Table

    table = Table(title=f"Info: {result['name']}", show_header=False, box=None, padding=(0, 2))
    table.add_column("Property", style="bold cyan")
    table.add_column("Value")

    table.add_row("Name", result["name"])
    table.add_row("Path", result["path"])
    table.add_row("Parent", result["parent"])
    table.add_row("Type", result["type"])

    if result["size_bytes"] is not None:
        table.add_row("Size", f"{result['size_human']} ({result['size_bytes']:,} bytes)")

    table.add_row("Mode", result["mode"])
    table.add_row("Created", result["created"])
    table.add_row("Modified", result["modified"])
    table.add_row("Accessed", result["accessed"])
    table.add_row("Readable", str(result["readable"]))
    table.add_row("Writable", str(result["writable"]))
    table.add_row("Executable", str(result["executable"]))
    table.add_row("Absolute", str(result["is_absolute"]))

    if result["suffix"]:
        table.add_row("Extension", result["suffix"])
    if result["stem"]:
        table.add_row("Stem", result["stem"])

    if "symlink_target" in result:
        table.add_row("Symlink Target", result["symlink_target"])

    if "child_count" in result:
        table.add_row("Children", str(result["child_count"]))
        table.add_row("Child Files", str(result["child_files"]))
        table.add_row("Child Dirs", str(result["child_dirs"]))

    console.print(table)
