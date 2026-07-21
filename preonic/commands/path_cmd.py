"""Path manipulation commands."""

from __future__ import annotations

import json as json_mod
from typing import Annotated

import typer

from preonic.core.context import get_context
from preonic.formatters.output import console, print_error, print_success

app = typer.Typer(
    invoke_without_command=True,
    help="Path manipulation and inspection utilities.",
)


@app.callback(invoke_without_command=True)
def _main(ctx: typer.Context) -> None:
    if ctx.invoked_subcommand is not None:
        return
    console.print("Use [cyan]'preonic path --help'[/] for available commands.")


@app.command()
def normalize(
    ctx: typer.Context,
    path: Annotated[str, typer.Argument(help="Path to normalize.")],
) -> None:
    """Normalize a path (resolve .. and .)."""
    from preonic.services.path_service import PathService

    obj = get_context(ctx)
    try:
        result = PathService.normalize(path)
    except Exception as exc:
        print_error(str(exc))
        raise typer.Exit(code=1) from exc

    if obj.json_mode:
        console.print(json_mod.dumps({"input": path, "normalized": result}, indent=2))
    else:
        print_success(f"{result}")


@app.command()
def absolute(
    ctx: typer.Context,
    path: Annotated[str, typer.Argument(help="Path to convert to absolute.")],
) -> None:
    """Convert a path to its absolute form."""
    from preonic.services.path_service import PathService

    obj = get_context(ctx)
    try:
        result = PathService.absolute(path)
    except Exception as exc:
        print_error(str(exc))
        raise typer.Exit(code=1) from exc

    if obj.json_mode:
        console.print(json_mod.dumps({"input": path, "absolute": result}, indent=2))
    else:
        print_success(f"{result}")


@app.command()
def relative(
    ctx: typer.Context,
    path: Annotated[str, typer.Argument(help="Path to make relative.")],
    from_start: Annotated[
        str, typer.Option("--from", "-f", help="Start path for relative computation.")
    ] = ".",
) -> None:
    """Get the relative path from a start directory."""
    from preonic.services.path_service import PathService

    obj = get_context(ctx)
    try:
        result = PathService.relative(path, from_start)
    except Exception as exc:
        print_error(str(exc))
        raise typer.Exit(code=1) from exc

    if obj.json_mode:
        console.print(
            json_mod.dumps({"input": path, "start": from_start, "relative": result}, indent=2)
        )
    else:
        print_success(f"{result}")


@app.command()
def resolve(
    ctx: typer.Context,
    path: Annotated[str, typer.Argument(help="Path to resolve.")],
) -> None:
    """Resolve symlinks and normalize a path."""
    from preonic.services.path_service import PathService

    obj = get_context(ctx)
    try:
        result = PathService.resolve(path)
    except Exception as exc:
        print_error(str(exc))
        raise typer.Exit(code=1) from exc

    if obj.json_mode:
        console.print(json_mod.dumps({"input": path, "resolved": result}, indent=2))
    else:
        print_success(f"{result}")


@app.command()
def exists(
    ctx: typer.Context,
    path: Annotated[str, typer.Argument(help="Path to check.")],
) -> None:
    """Check if a path exists."""
    from preonic.services.path_service import PathService

    obj = get_context(ctx)
    result = PathService.exists(path)

    if obj.json_mode:
        console.print(json_mod.dumps({"path": path, "exists": result}, indent=2))
    else:
        if result:
            print_success(f"{path} exists")
        else:
            print_error(f"{path} does not exist")
            raise typer.Exit(code=1)


@app.command()
def join(
    ctx: typer.Context,
    first: Annotated[str, typer.Argument(help="First path component.")],
    rest: Annotated[list[str] | None, typer.Argument(help="Additional path components.")] = None,
) -> None:
    """Join multiple path components into one path."""
    from preonic.services.path_service import PathService

    obj = get_context(ctx)
    parts = [first] + (rest or [])
    try:
        result = PathService.join(*parts)
    except Exception as exc:
        print_error(str(exc))
        raise typer.Exit(code=1) from exc

    if obj.json_mode:
        console.print(json_mod.dumps({"parts": parts, "joined": result}, indent=2))
    else:
        print_success(f"{result}")


@app.command()
def split(
    ctx: typer.Context,
    path: Annotated[str, typer.Argument(help="Path to split.")],
) -> None:
    """Split a path into its components."""
    from preonic.services.path_service import PathService

    obj = get_context(ctx)
    try:
        result = PathService.split(path)
    except Exception as exc:
        print_error(str(exc))
        raise typer.Exit(code=1) from exc

    if obj.json_mode:
        console.print(json_mod.dumps(result, indent=2))
    else:
        from rich.table import Table

        table = Table(show_header=False, box=None, padding=(0, 2))
        table.add_column("Component", style="bold cyan")
        table.add_column("Value")

        for key, value in result.items():
            table.add_row(key, str(value))

        console.print(table)


@app.command()
def info(
    ctx: typer.Context,
    path: Annotated[str, typer.Argument(help="Path to inspect.")],
) -> None:
    """Show detailed information about a path."""
    from preonic.services.path_service import PathService

    obj = get_context(ctx)
    try:
        result = PathService.info(path)
    except Exception as exc:
        print_error(str(exc))
        raise typer.Exit(code=1) from exc

    if obj.json_mode:
        console.print(json_mod.dumps(result, indent=2, default=str))
    else:
        from rich.table import Table

        table = Table(show_header=False, box=None, padding=(0, 2))
        table.add_column("Property", style="bold cyan")
        table.add_column("Value")

        table.add_row("Path", result["path"])
        table.add_row("Type", result["type"])
        table.add_row("Exists", str(result["exists"]))
        table.add_row("Size", f"{result['size_bytes']:,} bytes")
        table.add_row("Permissions", result["permissions"])
        table.add_row("Mode (octal)", result["mode_octal"])
        table.add_row("Owner UID", str(result["owner_uid"]))
        table.add_row("Group GID", str(result["group_gid"]))
        table.add_row("Modified", str(result["modified"]))
        table.add_row("Created", str(result["created"]))
        table.add_row("Accessed", str(result["accessed"]))
        table.add_row("Is Symlink", str(result["is_symlink"]))
        if result["link_target"]:
            table.add_row("Link Target", result["link_target"])
        table.add_row("Parent", result["parent"])
        table.add_row("Name", result["name"])
        table.add_row("Stem", result["stem"])
        table.add_row("Suffix", result["suffix"])

        console.print(table)
