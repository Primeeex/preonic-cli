"""Service commands — list, status, start, stop, restart system services."""

from __future__ import annotations

import json
from typing import Annotated

import typer

from preonic.core.context import get_context
from preonic.exceptions import CommandError, PlatformError
from preonic.formatters.output import console, print_error, print_info, print_success

app = typer.Typer(
    invoke_without_command=True,
    help="Manage system services: list, start, stop, restart.",
)


@app.callback(invoke_without_command=True)
def _main(ctx: typer.Context) -> None:
    if ctx.invoked_subcommand is not None:
        return
    console.print("Use [cyan]'preonic service --help'[/] for available commands.")


@app.command(name="list")
def list_services(
    ctx: typer.Context,
    state_filter: Annotated[
        str | None,
        typer.Option("--filter", help="Filter by state (e.g. running, stopped)."),
    ] = None,
) -> None:
    """List all system services."""
    from preonic.services.service_manager_service import ServiceManagerService

    obj = get_context(ctx)

    try:
        services = ServiceManagerService.list_services()
    except (CommandError, PlatformError) as exc:
        print_error(str(exc))
        raise typer.Exit(code=1) from exc

    if state_filter:
        sf = state_filter.lower()
        services = [s for s in services if sf in s.get("status", "").lower()]

    if obj.json_mode:
        typer.echo(json.dumps(services, indent=2, default=str))
        return

    if not services:
        print_info("No services found.")
        return

    from rich.table import Table

    table = Table(box=None, padding=(0, 2))
    table.add_column("Name", style="bold cyan")
    table.add_column("Status")
    table.add_column("Enabled")
    table.add_column("Description")

    for svc in services:
        status = svc.get("status", "")
        enabled = svc.get("enabled", "")
        if isinstance(enabled, bool):
            enabled = "[green]yes[/]" if enabled else "[red]no[/]"
        table.add_row(
            svc["name"],
            status,
            str(enabled),
            svc.get("description", ""),
        )

    console.print(table)
    print_info(f"Total: {len(services)} services")


@app.command()
def status(
    ctx: typer.Context,
    service: Annotated[str, typer.Argument(help="Service name.")],
) -> None:
    """Show detailed status for a service."""
    from preonic.services.service_manager_service import ServiceManagerService

    obj = get_context(ctx)

    try:
        data = ServiceManagerService.get_status(service)
    except (CommandError, PlatformError) as exc:
        print_error(str(exc))
        raise typer.Exit(code=1) from exc

    if obj.json_mode:
        typer.echo(json.dumps(data, indent=2, default=str))
        return

    from rich.table import Table

    table = Table(show_header=False, box=None, padding=(0, 2))
    table.add_column("Property", style="bold cyan")
    table.add_column("Value")

    table.add_row("Name", data["name"])
    table.add_row("Status", data.get("status", ""))
    if "enabled" in data:
        table.add_row("Enabled", str(data["enabled"]))
    if data.get("pid"):
        table.add_row("PID", data["pid"])
    if data.get("description"):
        table.add_row("Description", data["description"])

    console.print(table)

    if data.get("details"):
        console.print()
        console.print(data["details"])

    print_success(f"Service '{service}' status retrieved")


@app.command()
def start(
    ctx: typer.Context,
    service: Annotated[str, typer.Argument(help="Service name.")],
) -> None:
    """Start a system service."""
    from preonic.services.service_manager_service import ServiceManagerService

    obj = get_context(ctx)

    try:
        data = ServiceManagerService.start_service(service)
    except (CommandError, PlatformError) as exc:
        print_error(str(exc))
        raise typer.Exit(code=1) from exc

    if obj.json_mode:
        typer.echo(json.dumps(data, indent=2, default=str))
        return

    print_success(f"Service '{service}' started successfully")


@app.command()
def stop(
    ctx: typer.Context,
    service: Annotated[str, typer.Argument(help="Service name.")],
) -> None:
    """Stop a system service."""
    from preonic.services.service_manager_service import ServiceManagerService

    obj = get_context(ctx)

    try:
        data = ServiceManagerService.stop_service(service)
    except (CommandError, PlatformError) as exc:
        print_error(str(exc))
        raise typer.Exit(code=1) from exc

    if obj.json_mode:
        typer.echo(json.dumps(data, indent=2, default=str))
        return

    print_success(f"Service '{service}' stopped successfully")


@app.command()
def restart(
    ctx: typer.Context,
    service: Annotated[str, typer.Argument(help="Service name.")],
) -> None:
    """Restart a system service."""
    from preonic.services.service_manager_service import ServiceManagerService

    obj = get_context(ctx)

    try:
        data = ServiceManagerService.restart_service(service)
    except (CommandError, PlatformError) as exc:
        print_error(str(exc))
        raise typer.Exit(code=1) from exc

    if obj.json_mode:
        typer.echo(json.dumps(data, indent=2, default=str))
        return

    print_success(f"Service '{service}' restarted successfully")
