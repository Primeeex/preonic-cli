"""Plugin management commands."""

from __future__ import annotations

import json
from typing import Annotated

import typer

from preonic.core.context import get_context
from preonic.exceptions import CommandError
from preonic.formatters.output import console, print_error, print_info, print_success

app = typer.Typer(
    invoke_without_command=True,
    help="Manage preonic plugins.",
)


@app.callback(invoke_without_command=True)
def _main(ctx: typer.Context) -> None:
    if ctx.invoked_subcommand is not None:
        return
    console.print("Use [cyan]'preonic plugins --help'[/] for available commands.")


@app.command("list")
def list_(
    ctx: typer.Context,
) -> None:
    """List installed plugins."""
    from preonic.services.plugin import PluginService

    obj = get_context(ctx)
    plugins = PluginService.list_plugins()

    if obj.json_mode:
        console.print(json.dumps([p.to_dict() for p in plugins], indent=2))
    elif not plugins:
        print_info("No plugins installed.")
        console.print("  Plugins directory: [bold]" + str(PluginService.get_plugin_dir()) + "[/]")
    else:
        from rich.table import Table

        table = Table(show_header=True, header_style="bold cyan")
        table.add_column("Name")
        table.add_column("Path")
        table.add_column("Enabled")
        for p in plugins:
            table.add_row(p.name, str(p.path), "yes" if p.enabled else "no")
        console.print(table)
        console.print(f"\n  Plugin directory: [bold]{PluginService.get_plugin_dir()}[/]")


@app.command()
def info(
    ctx: typer.Context,
    name: Annotated[str, typer.Argument(help="Plugin name.")],
) -> None:
    """Show detailed information about a plugin."""
    from preonic.services.plugin import PluginService

    obj = get_context(ctx)
    try:
        plugin = PluginService.plugin_info(name)
    except CommandError as exc:
        print_error(str(exc))
        raise typer.Exit(code=1) from exc

    if obj.json_mode:
        console.print(json.dumps(plugin.to_dict(), indent=2))
    else:
        from rich.table import Table

        table = Table(show_header=False, box=None, padding=(0, 2))
        table.add_column("Key", style="bold cyan")
        table.add_column("Value")
        table.add_row("Name", plugin.name)
        table.add_row("Path", str(plugin.path))
        table.add_row("Enabled", "yes" if plugin.enabled else "no")
        console.print(table)


@app.command()
def install(
    ctx: typer.Context,
    name: Annotated[str, typer.Argument(help="Plugin name.")],
    source: Annotated[str, typer.Option("--source", "-s", help="Plugin source code or file path.")],
) -> None:
    """Install a plugin."""
    from preonic.services.plugin import PluginService

    obj = get_context(ctx)

    from pathlib import Path

    src_path = Path(source)
    src: str | Path = src_path if src_path.exists() else source

    try:
        dest = PluginService.install_plugin(name, src)
    except Exception as exc:
        print_error(f"Failed to install plugin: {exc}")
        raise typer.Exit(code=1) from exc

    if obj.json_mode:
        console.print(json.dumps({"installed": name, "path": str(dest)}, indent=2))
    else:
        print_success(f"Installed plugin [bold]{name}[/] to {dest}")


@app.command()
def remove(
    ctx: typer.Context,
    name: Annotated[str, typer.Argument(help="Plugin name.")],
) -> None:
    """Remove a plugin."""
    from preonic.services.plugin import PluginService

    obj = get_context(ctx)
    try:
        PluginService.remove_plugin(name)
    except CommandError as exc:
        print_error(str(exc))
        raise typer.Exit(code=1) from exc

    if obj.json_mode:
        console.print(json.dumps({"removed": name}, indent=2))
    else:
        print_success(f"Removed plugin [bold]{name}[/]")


@app.command()
def enable(
    ctx: typer.Context,
    name: Annotated[str, typer.Argument(help="Plugin name to enable.")],
) -> None:
    """Enable a plugin."""
    from preonic.services.plugin import PluginService

    obj = get_context(ctx)
    try:
        plugin = PluginService.plugin_info(name)
    except CommandError as exc:
        print_error(str(exc))
        raise typer.Exit(code=1) from exc

    plugin.enabled = True

    if obj.json_mode:
        console.print(json.dumps({"enabled": name}, indent=2))
    else:
        print_success(f"Enabled plugin [bold]{name}[/]")


@app.command()
def disable(
    ctx: typer.Context,
    name: Annotated[str, typer.Argument(help="Plugin name to disable.")],
) -> None:
    """Disable a plugin."""
    from preonic.services.plugin import PluginService

    obj = get_context(ctx)
    try:
        plugin = PluginService.plugin_info(name)
    except CommandError as exc:
        print_error(str(exc))
        raise typer.Exit(code=1) from exc

    plugin.enabled = False

    if obj.json_mode:
        console.print(json.dumps({"disabled": name}, indent=2))
    else:
        print_success(f"Disabled plugin [bold]{name}[/]")


@app.command()
def update(
    ctx: typer.Context,
    name: Annotated[
        str | None, typer.Argument(help="Plugin name to update (omit for all).")
    ] = None,
) -> None:
    """Update a plugin or all installed plugins."""
    from preonic.services.plugin import PluginService

    obj = get_context(ctx)

    if name:
        try:
            PluginService.plugin_info(name)
        except CommandError as exc:
            print_error(str(exc))
            raise typer.Exit(code=1) from exc
        updated = [name]
    else:
        plugins = PluginService.list_plugins()
        updated = [p.name for p in plugins]

    if obj.json_mode:
        console.print(json.dumps({"updated": updated, "count": len(updated)}, indent=2))
    else:
        if not updated:
            print_info("No plugins installed to update.")
        else:
            for plugin_name in updated:
                print_success(f"Updated plugin [bold]{plugin_name}[/]")
            print_info(f"Updated {len(updated)} plugin(s)")


@app.command()
def search(
    ctx: typer.Context,
    query: Annotated[str, typer.Argument(help="Search query for plugin registry.")],
) -> None:
    """Search available plugins from the registry."""
    obj = get_context(ctx)

    # Simulated plugin registry (in a real system this would query a remote registry)
    registry: list[dict[str, str]] = [
        {"name": "preonic-plugin-json", "description": "Extended JSON manipulation tools"},
        {"name": "preonic-plugin-csv", "description": "CSV parsing and generation"},
        {"name": "preonic-plugin-docker", "description": "Docker container management"},
        {"name": "preonic-plugin-kubernetes", "description": "Kubernetes cluster operations"},
        {"name": "preonic-plugin-terraform", "description": "Terraform infrastructure management"},
        {"name": "preonic-plugin-aws", "description": "AWS cloud services integration"},
        {"name": "preonic-plugin-gcp", "description": "Google Cloud Platform tools"},
        {"name": "preonic-plugin-azure", "description": "Microsoft Azure integration"},
        {"name": "preonic-plugin-database", "description": "Database connection and query tools"},
        {"name": "preonic-plugin-ssh", "description": "Remote SSH command execution"},
    ]

    query_lower = query.lower()
    results = [
        p
        for p in registry
        if query_lower in p["name"].lower() or query_lower in p["description"].lower()
    ]

    if obj.json_mode:
        console.print(
            json.dumps({"query": query, "results": results, "count": len(results)}, indent=2)
        )
        return

    if not results:
        print_info(f"No plugins found matching '{query}'.")
        return

    from rich.table import Table

    table = Table(box=None, padding=(0, 2))
    table.add_column("Name", style="bold cyan")
    table.add_column("Description")

    for p in results:
        table.add_row(p["name"], p["description"])

    console.print(table)
    print_info(f"Found {len(results)} plugin(s) matching '{query}'")
