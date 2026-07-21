"""Configuration management commands.

Provides subcommands for viewing, editing, and managing the preonic
configuration file.
"""

from __future__ import annotations

import json
from typing import Annotated, Any

import typer

from preonic.core.context import get_context
from preonic.formatters.output import console, print_error, print_success

app = typer.Typer(help="Manage preonic configuration.", rich_markup_mode="rich")


def _output(ctx: typer.Context, data: dict[str, Any], human_fn: Any = None) -> None:
    """Output data as JSON or via the human function."""
    obj = get_context(ctx)
    if obj.json_mode:
        console.print(json.dumps(data, indent=2, default=str))
    elif human_fn is not None:
        human_fn()
    else:
        for k, v in data.items():
            console.print(f"  [bold cyan]{k}[/] = {v}")


@app.command()
def show(
    ctx: typer.Context,
) -> None:
    """Show the current configuration."""
    from preonic.services.configuration import ConfigurationService

    obj = get_context(ctx)
    config = ConfigurationService.get_config()
    data = config.model_dump()

    if obj.json_mode:
        console.print(json.dumps(data, indent=2, default=str))
        return

    from rich.panel import Panel
    from rich.table import Table

    table = Table(show_header=True, header_style="bold cyan", box=None)
    table.add_column("Key")
    table.add_column("Value")

    flat = ConfigurationService.get_all_values()
    for k, v in flat.items():
        table.add_row(k, str(v))

    console.print(Panel(table, title="[bold]Configuration[/]", border_style="cyan"))


@app.command()
def get(
    ctx: typer.Context,
    key: Annotated[str, typer.Argument(help="Configuration key (dot notation)")],
) -> None:
    """Get a configuration value by key."""
    from preonic.services.configuration import ConfigurationService

    obj = get_context(ctx)
    try:
        value = ConfigurationService.get_value(key)
    except Exception as exc:
        print_error(str(exc))
        raise typer.Exit(code=1) from exc

    if obj.json_mode:
        console.print(json.dumps({key: value}, indent=2, default=str))
    else:
        console.print(f"  [bold cyan]{key}[/] = {value}")


@app.command(name="set")
def set_(
    ctx: typer.Context,
    key: Annotated[str, typer.Argument(help="Configuration key (dot notation)")],
    value: Annotated[str, typer.Argument(help="New value")],
) -> None:
    """Set a configuration value."""
    from preonic.services.configuration import ConfigurationService

    obj = get_context(ctx)
    try:
        ConfigurationService.set_value(key, value)
    except Exception as exc:
        print_error(str(exc))
        raise typer.Exit(code=1) from exc

    if obj.json_mode:
        console.print(json.dumps({"set": key, "value": value}, indent=2))
    else:
        print_success(f"Set [bold]{key}[/] = {value}")


@app.command()
def unset(
    ctx: typer.Context,
    key: Annotated[str, typer.Argument(help="Configuration key (dot notation)")],
) -> None:
    """Reset a configuration value to its default."""
    from preonic.services.configuration import ConfigurationService

    obj = get_context(ctx)
    try:
        ConfigurationService.unset_value(key)
    except Exception as exc:
        print_error(str(exc))
        raise typer.Exit(code=1) from exc

    if obj.json_mode:
        console.print(json.dumps({"unset": key}, indent=2))
    else:
        print_success(f"Reset [bold]{key}[/] to default")


@app.command()
def edit(
    ctx: typer.Context,
) -> None:
    """Open the configuration file in an editor."""
    import os
    import subprocess

    from preonic.services.configuration import ConfigurationService

    config_path = ConfigurationService.get_config_path()
    editor = os.environ.get("EDITOR") or os.environ.get("VISUAL") or "vi"

    if not config_path.exists():
        ConfigurationService.get_manager().ensure_defaults()

    console.print(f"Opening [bold]{config_path}[/] in [bold]{editor}[/]...")
    try:
        subprocess.run([editor, str(config_path)], check=True)
    except FileNotFoundError:
        print_error(f"Editor not found: {editor}. Set $EDITOR or $VISUAL.")
        raise typer.Exit(code=1) from None
    except subprocess.CalledProcessError as exc:
        print_error(f"Editor exited with code {exc.returncode}")
        raise typer.Exit(code=1) from exc

    result = ConfigurationService.validate_config()
    if result.valid:
        print_success("Configuration is valid after editing")
    else:
        print_error(f"Configuration validation failed: {'; '.join(result.errors)}")


@app.command()
def reset(
    ctx: typer.Context,
    force: Annotated[bool, typer.Option("--force", "-f", help="Skip confirmation prompt")] = False,
) -> None:
    """Reset configuration to defaults (backs up current first)."""
    from preonic.services.configuration import ConfigurationService
    from preonic.utils.commands import confirm_prompt

    obj = get_context(ctx)

    if not force and not confirm_prompt("Reset configuration to defaults?"):
        if obj.json_mode:
            console.print(json.dumps({"cancelled": True}, indent=2))
        else:
            console.print("Cancelled.")
        raise typer.Exit()

    backup = ConfigurationService.reset_config()

    if obj.json_mode:
        console.print(
            json.dumps({"reset": True, "backup": str(backup) if backup else None}, indent=2)
        )
    else:
        if backup:
            print_success(f"Configuration reset. Backup saved to [bold]{backup}[/]")
        else:
            print_success("Configuration reset to defaults")


@app.command()
def path(
    ctx: typer.Context,
) -> None:
    """Show the configuration file path."""
    from preonic.services.configuration import ConfigurationService

    obj = get_context(ctx)
    config_path = ConfigurationService.get_config_path()

    if obj.json_mode:
        console.print(json.dumps({"path": str(config_path)}, indent=2))
    else:
        console.print(str(config_path))


@app.command()
def validate(
    ctx: typer.Context,
) -> None:
    """Validate the current configuration file."""
    from preonic.services.configuration import ConfigurationService

    obj = get_context(ctx)
    result = ConfigurationService.validate_config()

    if obj.json_mode:
        console.print(
            json.dumps(
                {
                    "valid": result.valid,
                    "message": result.message,
                    "errors": result.errors,
                },
                indent=2,
            )
        )
    elif result.valid:
        print_success(result.message or "Configuration is valid")
    else:
        print_error(f"Configuration is invalid: {'; '.join(result.errors)}")
        raise typer.Exit(code=1)
