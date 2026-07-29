"""Archive management commands."""

from __future__ import annotations

import json as json_mod
from typing import Annotated, Any

import typer

from preonic.core.context import get_context
from preonic.formatters.output import console, print_error, print_success

app = typer.Typer(
    invoke_without_command=True,
    help="Create and extract archives (zip, tar.gz, tar.xz).",
)


@app.callback(invoke_without_command=True)
def _main(ctx: typer.Context) -> None:
    if ctx.invoked_subcommand is not None:
        return
    console.print("Use [cyan]'preonic archive --help'[/] for available commands.")


# ── helpers ──────────────────────────────────────────────────────────


def _format_bytes(size: float) -> str:
    """Human-readable byte count."""
    for unit in ("B", "KiB", "MiB", "GiB", "TiB"):
        if abs(size) < 1024:
            return f"{size:.1f} {unit}"
        size /= 1024
    return f"{size:.1f} PiB"


def _print_table(title: str, data: dict[str, Any], rows: list[tuple[str, str]]) -> None:
    from rich.table import Table

    table = Table(title=title, show_header=False, box=None, padding=(0, 2))
    table.add_column("Property", style="bold cyan")
    table.add_column("Value")
    for label, value in rows:
        table.add_row(label, value)
    console.print(table)


def _print_list_table(data: dict[str, Any]) -> None:
    from rich.table import Table

    entries: list[dict[str, Any]] = data.get("entries", [])
    table = Table(
        title=f"Contents of {data['archive']}",
        show_lines=False,
    )
    table.add_column("Name", style="bold")
    table.add_column("Size", justify="right")
    if any("compressed_size" in e for e in entries):
        table.add_column("Compressed", justify="right")

    for entry in entries:
        cols: list[str] = [
            entry["name"],
            _format_bytes(entry["size"]),
        ]
        if "compressed_size" in entry:
            cols.append(_format_bytes(entry["compressed_size"]))
        table.add_row(*cols)

    console.print(table)


# ── zip ──────────────────────────────────────────────────────────────


@app.command()
def zip_cmd(
    ctx: typer.Context,
    paths: Annotated[list[str], typer.Argument(help="Files or directories to archive.")],
    output: Annotated[str, typer.Option("--output", "-o", help="Output zip file path.")],
    overwrite: Annotated[
        bool, typer.Option("--overwrite", help="Overwrite existing output file.")
    ] = False,
    compress_level: Annotated[
        int, typer.Option("--compress-level", "-l", help="Compression level 0-9 (0=store, 9=max).")
    ] = 6,
    json_mode: Annotated[bool, typer.Option("--json", help="Output as JSON.")] = False,
    progress: Annotated[bool, typer.Option("--progress", help="Show progress indicator.")] = False,
) -> None:
    """Create a zip archive from files or directories."""
    from rich.progress import BarColumn, Progress, SpinnerColumn, TaskProgressColumn, TextColumn

    from preonic.services.archive_service import ArchiveService

    obj = get_context(ctx)
    use_json = json_mode or obj.json_mode

    try:
        if progress:
            with Progress(
                SpinnerColumn(),
                TextColumn("[progress.description]{task.description}"),
                BarColumn(),
                TaskProgressColumn(),
                console=console,
            ) as rich_progress:
                task = rich_progress.add_task("Archiving...", total=None)

                def _on_entry(name: str) -> None:
                    rich_progress.update(task, advance=1, description=f"[cyan]+[/] {name}")

                result = ArchiveService.create_zip(
                    paths,
                    output,
                    overwrite=overwrite,
                    compress_level=compress_level,
                    progress_callback=_on_entry,
                )
        else:
            result = ArchiveService.create_zip(
                paths,
                output,
                overwrite=overwrite,
                compress_level=compress_level,
            )
    except Exception as exc:
        print_error(str(exc))
        raise typer.Exit(code=1) from None

    if use_json:
        console.print(json_mod.dumps(result, indent=2))
        return

    _print_table(
        "Zip Archive Created",
        result,
        [
            ("Archive", result["archive"]),
            ("Files", str(result["file_count"])),
            ("Uncompressed", _format_bytes(result["total_size_bytes"])),
            ("Archive size", _format_bytes(result["archive_size_bytes"])),
            (
                "Ratio",
                f"{(1 - result['archive_size_bytes'] / max(result['total_size_bytes'], 1)) * 100:.1f}%",
            ),
            ("Compress level", str(compress_level)),
        ],
    )
    print_success(f"Created {result['archive']}")


@app.command(name="unzip")
def unzip_cmd(
    ctx: typer.Context,
    archive: Annotated[str, typer.Argument(help="Zip archive to extract.")],
    output_dir: Annotated[
        str, typer.Option("--output-dir", "-d", help="Destination directory.")
    ] = ".",
    overwrite: Annotated[
        bool, typer.Option("--overwrite", help="Overwrite existing files.")
    ] = False,
    json_mode: Annotated[bool, typer.Option("--json", help="Output as JSON.")] = False,
    progress: Annotated[bool, typer.Option("--progress", help="Show progress indicator.")] = False,
) -> None:
    """Extract a zip archive."""
    from rich.progress import BarColumn, Progress, SpinnerColumn, TaskProgressColumn, TextColumn

    from preonic.services.archive_service import ArchiveService

    obj = get_context(ctx)
    use_json = json_mode or obj.json_mode

    # Warn about password-protected archives
    try:
        if ArchiveService.detect_password(archive):
            console.print(
                "[bold yellow]Warning:[/] This archive is password-protected. "
                "Extraction may fail without a password."
            )
    except Exception:
        pass

    try:
        if progress:
            with Progress(
                SpinnerColumn(),
                TextColumn("[progress.description]{task.description}"),
                BarColumn(),
                TaskProgressColumn(),
                console=console,
            ) as rich_progress:
                task = rich_progress.add_task("Extracting...", total=None)

                def _on_entry(name: str) -> None:
                    rich_progress.update(task, advance=1, description=f"[cyan]-[/] {name}")

                result = ArchiveService.extract_zip(
                    archive,
                    output_dir,
                    overwrite=overwrite,
                    progress_callback=_on_entry,
                )
        else:
            result = ArchiveService.extract_zip(
                archive,
                output_dir,
                overwrite=overwrite,
            )
    except Exception as exc:
        print_error(str(exc))
        raise typer.Exit(code=1) from None

    if use_json:
        console.print(json_mod.dumps(result, indent=2))
        return

    _print_table(
        "Zip Archive Extracted",
        result,
        [
            ("Archive", result["archive"]),
            ("Destination", result["output_dir"]),
            ("Files", str(result["file_count"])),
            ("Total size", _format_bytes(result["total_size_bytes"])),
        ],
    )
    print_success(f"Extracted to {result['output_dir']}")


# ── tar ──────────────────────────────────────────────────────────────


@app.command()
def tar_cmd(
    ctx: typer.Context,
    paths: Annotated[list[str], typer.Argument(help="Files or directories to archive.")],
    output: Annotated[str, typer.Option("--output", "-o", help="Output tar file path.")],
    compression: Annotated[
        str, typer.Option("--compression", "-c", help="Compression: gz, xz, bz2, or none.")
    ] = "gz",
    overwrite: Annotated[
        bool, typer.Option("--overwrite", help="Overwrite existing output file.")
    ] = False,
    json_mode: Annotated[bool, typer.Option("--json", help="Output as JSON.")] = False,
    progress: Annotated[bool, typer.Option("--progress", help="Show progress indicator.")] = False,
) -> None:
    """Create a tar archive with optional compression."""
    from rich.progress import BarColumn, Progress, SpinnerColumn, TaskProgressColumn, TextColumn

    from preonic.services.archive_service import ArchiveService

    obj = get_context(ctx)
    use_json = json_mode or obj.json_mode

    comp = "" if compression == "none" else compression

    try:
        if progress:
            with Progress(
                SpinnerColumn(),
                TextColumn("[progress.description]{task.description}"),
                BarColumn(),
                TaskProgressColumn(),
                console=console,
            ) as rich_progress:
                task = rich_progress.add_task("Archiving...", total=None)

                def _on_entry(name: str) -> None:
                    rich_progress.update(task, advance=1, description=f"[cyan]+[/] {name}")

                result = ArchiveService.create_tar(
                    paths,
                    output,
                    compression=comp,
                    overwrite=overwrite,
                    progress_callback=_on_entry,
                )
        else:
            result = ArchiveService.create_tar(
                paths,
                output,
                compression=comp,
                overwrite=overwrite,
            )
    except Exception as exc:
        print_error(str(exc))
        raise typer.Exit(code=1) from None

    if use_json:
        console.print(json_mod.dumps(result, indent=2))
        return

    _print_table(
        "Tar Archive Created",
        result,
        [
            ("Archive", result["archive"]),
            ("Compression", result["compression"]),
            ("Files", str(result["file_count"])),
            ("Uncompressed", _format_bytes(result["total_size_bytes"])),
            ("Archive size", _format_bytes(result["archive_size_bytes"])),
            (
                "Ratio",
                f"{(1 - result['archive_size_bytes'] / max(result['total_size_bytes'], 1)) * 100:.1f}%",
            ),
        ],
    )
    print_success(f"Created {result['archive']}")


@app.command(name="untar")
def untar_cmd(
    ctx: typer.Context,
    archive: Annotated[str, typer.Argument(help="Tar archive to extract.")],
    output_dir: Annotated[
        str, typer.Option("--output-dir", "-d", help="Destination directory.")
    ] = ".",
    json_mode: Annotated[bool, typer.Option("--json", help="Output as JSON.")] = False,
    progress: Annotated[bool, typer.Option("--progress", help="Show progress indicator.")] = False,
) -> None:
    """Extract a tar archive."""
    from rich.progress import BarColumn, Progress, SpinnerColumn, TaskProgressColumn, TextColumn

    from preonic.services.archive_service import ArchiveService

    obj = get_context(ctx)
    use_json = json_mode or obj.json_mode

    try:
        if progress:
            with Progress(
                SpinnerColumn(),
                TextColumn("[progress.description]{task.description}"),
                BarColumn(),
                TaskProgressColumn(),
                console=console,
            ) as rich_progress:
                task = rich_progress.add_task("Extracting...", total=None)

                def _on_entry(name: str) -> None:
                    rich_progress.update(task, advance=1, description=f"[cyan]-[/] {name}")

                result = ArchiveService.extract_tar(
                    archive,
                    output_dir,
                    progress_callback=_on_entry,
                )
        else:
            result = ArchiveService.extract_tar(
                archive,
                output_dir,
            )
    except Exception as exc:
        print_error(str(exc))
        raise typer.Exit(code=1) from None

    if use_json:
        console.print(json_mod.dumps(result, indent=2))
        return

    _print_table(
        "Tar Archive Extracted",
        result,
        [
            ("Archive", result["archive"]),
            ("Destination", result["output_dir"]),
            ("Files", str(result["file_count"])),
            ("Total size", _format_bytes(result["total_size_bytes"])),
        ],
    )
    print_success(f"Extracted to {result['output_dir']}")


# ── list ─────────────────────────────────────────────────────────────


@app.command(name="list")
def list_cmd(
    ctx: typer.Context,
    archive: Annotated[str, typer.Argument(help="Archive to list.")],
    json_mode: Annotated[bool, typer.Option("--json", help="Output as JSON.")] = False,
) -> None:
    """List contents of a zip or tar archive."""
    from preonic.services.archive_service import ArchiveService

    obj = get_context(ctx)
    use_json = json_mode or obj.json_mode

    # Warn about password-protected archives
    try:
        if ArchiveService.detect_password(archive):
            console.print(
                "[bold yellow]Warning:[/] This archive appears to be password-protected. "
                "Some operations may require a password."
            )
    except Exception:
        pass

    try:
        result = ArchiveService.list_archive(archive)
    except Exception as exc:
        print_error(str(exc))
        raise typer.Exit(code=1) from None

    if use_json:
        console.print(json_mod.dumps(result, indent=2))
        return

    _print_list_table(result)
    console.print(
        f"\n[bold]{result['file_count']}[/] file(s), "
        f"[bold]{_format_bytes(result['total_size_bytes'])}[/] total"
    )
