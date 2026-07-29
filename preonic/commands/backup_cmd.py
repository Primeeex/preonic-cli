"""Backup management commands."""

from __future__ import annotations

import json as json_mod
from typing import Annotated, Any

import typer

from preonic.core.context import get_context
from preonic.formatters.output import console, print_error, print_success

app = typer.Typer(
    invoke_without_command=True,
    help="Create, restore, verify, and manage compressed backups.",
)


@app.callback(invoke_without_command=True)
def _main(ctx: typer.Context) -> None:
    if ctx.invoked_subcommand is not None:
        return
    console.print("Use [cyan]'preonic backup --help'[/] for available commands.")


# ── helpers ──────────────────────────────────────────────────────────


def _format_bytes(size: float) -> str:
    """Human-readable byte count."""
    for unit in ("B", "KiB", "MiB", "GiB", "TiB"):
        if abs(size) < 1024:
            return f"{size:.1f} {unit}"
        size /= 1024
    return f"{size:.1f} PiB"


def _print_backup_table(title: str, data: dict[str, Any]) -> None:
    from rich.table import Table

    table = Table(title=title, show_header=False, box=None, padding=(0, 2))
    table.add_column("Property", style="bold cyan")
    table.add_column("Value")
    for label, value in data.items():
        table.add_row(label, str(value))
    console.print(table)


# ── create ──────────────────────────────────────────────────────────


@app.command()
def create(
    ctx: typer.Context,
    source: Annotated[str, typer.Argument(help="File or directory to back up.")],
    output: Annotated[
        str | None, typer.Option("--output", "-o", help="Output archive path.")
    ] = None,
    name: Annotated[str, typer.Option("--name", "-n", help="Human-readable backup name.")] = "",
    exclude: Annotated[
        list[str] | None,
        typer.Option("--exclude", "-x", help="Glob patterns to exclude (repeatable)."),
    ] = None,
    json_mode: Annotated[bool, typer.Option("--json", help="Output as JSON.")] = False,
) -> None:
    """Create a compressed tar.gz backup."""
    from preonic.services.backup_service import BackupService

    obj = get_context(ctx)
    use_json = json_mode or obj.json_mode

    try:
        result = BackupService.create(
            source,
            output,
            exclude=exclude,
            name=name,
        )
    except Exception as exc:
        print_error(str(exc))
        raise typer.Exit(code=1) from None

    if use_json:
        typer.echo(json_mod.dumps(result, indent=2))
        return

    _print_backup_table(
        "Backup Created",
        {
            "ID": result["id"],
            "Name": result["name"],
            "Source": result["source"],
            "Path": result["path"],
            "Size": _format_bytes(result["size"]),
            "Files": result["file_count"],
            "Checksum": result["checksum"],
            "Created": result["created_at"],
        },
    )
    print_success(f"Backup {result['id']} created")


# ── restore ─────────────────────────────────────────────────────────


@app.command()
def restore(
    ctx: typer.Context,
    backup_id: Annotated[str, typer.Argument(help="Backup ID to restore.")],
    dest: Annotated[str, typer.Argument(help="Destination directory.")],
    overwrite: Annotated[
        bool, typer.Option("--overwrite", help="Overwrite existing files.")
    ] = False,
    json_mode: Annotated[bool, typer.Option("--json", help="Output as JSON.")] = False,
) -> None:
    """Restore files from a backup."""
    from preonic.services.backup_service import BackupService

    obj = get_context(ctx)
    use_json = json_mode or obj.json_mode

    try:
        result = BackupService.restore(backup_id, dest, overwrite=overwrite)
    except Exception as exc:
        print_error(str(exc))
        raise typer.Exit(code=1) from None

    if use_json:
        typer.echo(json_mod.dumps(result, indent=2))
        return

    _print_backup_table(
        "Backup Restored",
        {
            "ID": result["id"],
            "Name": result["name"],
            "Destination": result["destination"],
            "Files": result["file_count"],
            "Restored at": result["restored_at"],
        },
    )
    print_success(f"Restored backup {backup_id} to {result['destination']}")


# ── list ─────────────────────────────────────────────────────────────


@app.command(name="list")
def list_cmd(
    ctx: typer.Context,
    json_mode: Annotated[bool, typer.Option("--json", help="Output as JSON.")] = False,
) -> None:
    """List all backups."""
    from preonic.services.backup_service import BackupService

    obj = get_context(ctx)
    use_json = json_mode or obj.json_mode

    try:
        backups = BackupService.list_backups()
    except Exception as exc:
        print_error(str(exc))
        raise typer.Exit(code=1) from None

    if use_json:
        typer.echo(json_mod.dumps(backups, indent=2))
        return

    if not backups:
        console.print("[dim]No backups found.[/]")
        return

    from rich.table import Table

    table = Table(title="Backups")
    table.add_column("ID", style="bold")
    table.add_column("Name")
    table.add_column("Source")
    table.add_column("Size", justify="right")
    table.add_column("Files", justify="right")
    table.add_column("Created")

    for b in backups:
        table.add_row(
            b["id"],
            b["name"],
            b["source"],
            _format_bytes(b["size"]),
            str(b["file_count"]),
            b["created_at"],
        )

    console.print(table)


# ── verify ──────────────────────────────────────────────────────────


@app.command()
def verify(
    ctx: typer.Context,
    backup_id: Annotated[str, typer.Argument(help="Backup ID to verify.")],
    json_mode: Annotated[bool, typer.Option("--json", help="Output as JSON.")] = False,
) -> None:
    """Verify backup integrity via checksum."""
    from preonic.services.backup_service import BackupService

    obj = get_context(ctx)
    use_json = json_mode or obj.json_mode

    try:
        result = BackupService.verify(backup_id)
    except Exception as exc:
        print_error(str(exc))
        raise typer.Exit(code=1) from None

    if use_json:
        typer.echo(json_mod.dumps(result, indent=2))
        return

    status = "[bold green]VALID[/]" if result["valid"] else "[bold red]INVALID[/]"
    _print_backup_table(
        "Backup Verification",
        {
            "ID": result["id"],
            "Status": status,
            "Stored": result["checksum"],
            "Current": result["current_checksum"],
        },
    )
    if result["valid"]:
        print_success(f"Backup {backup_id} is intact")
    else:
        print_error(f"Backup {backup_id} checksum mismatch")


# ── delete ──────────────────────────────────────────────────────────


@app.command()
def delete(
    ctx: typer.Context,
    backup_id: Annotated[str, typer.Argument(help="Backup ID to delete.")],
    json_mode: Annotated[bool, typer.Option("--json", help="Output as JSON.")] = False,
) -> None:
    """Delete a backup archive and its metadata."""
    from preonic.services.backup_service import BackupService

    obj = get_context(ctx)
    use_json = json_mode or obj.json_mode

    try:
        result = BackupService.delete(backup_id)
    except Exception as exc:
        print_error(str(exc))
        raise typer.Exit(code=1) from None

    if use_json:
        typer.echo(json_mod.dumps(result, indent=2))
        return

    _print_backup_table(
        "Backup Deleted",
        {
            "ID": result["id"],
            "Deleted path": result["deleted_path"],
            "Deleted at": result["deleted_at"],
        },
    )
    print_success(f"Backup {backup_id} deleted")
