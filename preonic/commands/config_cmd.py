"""Configuration management commands.

Provides subcommands for viewing, editing, and managing the preonic
configuration file.
"""

from __future__ import annotations

import json as json_mod
import shutil
from datetime import UTC, datetime
from pathlib import Path
from typing import Annotated, Any

import typer

from preonic.core.context import get_context
from preonic.formatters.output import console, print_error, print_success

app = typer.Typer(help="Manage preonic configuration.", rich_markup_mode="rich")


def _output(ctx: typer.Context, data: dict[str, Any], human_fn: Any = None) -> None:
    """Output data as JSON or via the human function."""
    obj = get_context(ctx)
    if obj.json_mode:
        console.print(json_mod.dumps(data, indent=2, default=str))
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
        console.print(json_mod.dumps(data, indent=2, default=str))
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
        console.print(json_mod.dumps({key: value}, indent=2, default=str))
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
        console.print(json_mod.dumps({"set": key, "value": value}, indent=2))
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
        console.print(json_mod.dumps({"unset": key}, indent=2))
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
            console.print(json_mod.dumps({"cancelled": True}, indent=2))
        else:
            console.print("Cancelled.")
        raise typer.Exit()

    backup = ConfigurationService.reset_config()

    if obj.json_mode:
        console.print(
            json_mod.dumps({"reset": True, "backup": str(backup) if backup else None}, indent=2)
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
        console.print(json_mod.dumps({"path": str(config_path)}, indent=2))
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
            json_mod.dumps(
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


@app.command()
def backup(
    ctx: typer.Context,
) -> None:
    """Backup current configuration to ~/.config/preonic/config_backups/."""
    from preonic.services.configuration import ConfigurationService

    obj = get_context(ctx)
    manager = ConfigurationService.get_manager()
    config_path = manager.config_file

    if not config_path.is_file():
        print_error(f"Config file not found: {config_path}")
        raise typer.Exit(code=1)

    backup_dir = Path.home() / ".config" / "preonic" / "config_backups"

    try:
        backup_dir.mkdir(parents=True, exist_ok=True)
    except OSError as exc:
        print_error(f"Failed to create backup directory: {exc}")
        raise typer.Exit(code=1) from exc

    timestamp = datetime.now(tz=UTC).strftime("%Y%m%d_%H%M%S")
    backup_path = backup_dir / f"config_{timestamp}.yaml"

    try:
        shutil.copy2(config_path, backup_path)
    except OSError as exc:
        print_error(f"Failed to backup config: {exc}")
        raise typer.Exit(code=1) from exc

    data: dict[str, Any] = {
        "backup": str(backup_path),
        "source": str(config_path),
        "timestamp": timestamp,
    }

    if obj.json_mode:
        console.print(json_mod.dumps(data, indent=2))
        return

    print_success(f"Config backed up to {backup_path}")


@app.command()
def restore(
    ctx: typer.Context,
    backup_name: Annotated[str, typer.Argument(help="Backup filename (stem or full name).")],
) -> None:
    """Restore configuration from a backup."""
    from preonic.services.configuration import ConfigurationService

    obj = get_context(ctx)
    backup_dir = Path.home() / ".config" / "preonic" / "config_backups"

    if not backup_dir.is_dir():
        print_error(f"Backup directory not found: {backup_dir}")
        raise typer.Exit(code=1)

    backup_path = backup_dir / backup_name
    if not backup_path.suffix:
        backup_path = backup_path.with_suffix(".yaml")
    if not backup_path.is_file():
        print_error(f"Backup not found: {backup_path}")
        raise typer.Exit(code=1)

    manager = ConfigurationService.get_manager()
    config_path = manager.config_file

    try:
        shutil.copy2(backup_path, config_path)
    except OSError as exc:
        print_error(f"Failed to restore config: {exc}")
        raise typer.Exit(code=1) from exc

    result = ConfigurationService.validate_config()

    data: dict[str, Any] = {
        "backup": str(backup_path),
        "config": str(config_path),
        "valid": result.valid,
    }

    if obj.json_mode:
        console.print(json_mod.dumps(data, indent=2))
        return

    if result.valid:
        print_success(f"Config restored from {backup_path.name}")
    else:
        print_success(f"Config restored from {backup_path.name} (validation warning)")
        print_error(f"Validation: {'; '.join(result.errors)}")


@app.command()
def migrate(
    ctx: typer.Context,
) -> None:
    """Migrate configuration from an older version format."""
    from preonic.services.configuration import ConfigurationService

    obj = get_context(ctx)
    manager = ConfigurationService.get_manager()
    config_path = manager.config_file

    if not config_path.is_file():
        print_error(f"Config file not found: {config_path}")
        raise typer.Exit(code=1)

    try:
        import yaml

        raw_text = config_path.read_text(encoding="utf-8")
        raw = yaml.safe_load(raw_text)
    except (yaml.YAMLError, OSError) as exc:
        print_error(f"Failed to read config: {exc}")
        raise typer.Exit(code=1) from exc

    if not isinstance(raw, dict):
        print_error("Config file is not a valid YAML mapping.")
        raise typer.Exit(code=1)

    current_version = raw.get("version", 1)

    if current_version == 1:
        if "output" not in raw:
            raw["output"] = {}
        if "json" in raw["output"] and "json_mode" not in raw["output"]:
            raw["output"]["json_mode"] = raw["output"].pop("json")
        if "update" not in raw:
            raw["update"] = {"check": True}
        raw["version"] = 2
        migrated = True
    else:
        migrated = False

    if not migrated:
        data_mig: dict[str, Any] = {
            "version": current_version,
            "migrated": False,
            "message": "Configuration is already at the latest version.",
        }
        if obj.json_mode:
            console.print(json_mod.dumps(data_mig, indent=2))
        else:
            print_success("Configuration is already at the latest version.")
        return

    try:
        import yaml

        new_text = yaml.safe_dump(raw, default_flow_style=False, sort_keys=False)
        config_path.write_text(new_text, encoding="utf-8")
    except (yaml.YAMLError, OSError) as exc:
        print_error(f"Failed to write migrated config: {exc}")
        raise typer.Exit(code=1) from exc

    result = ConfigurationService.validate_config()

    data_mig2: dict[str, Any] = {
        "from_version": current_version,
        "to_version": raw.get("version"),
        "migrated": True,
        "valid": result.valid,
    }

    if obj.json_mode:
        console.print(json_mod.dumps(data_mig2, indent=2))
        return

    if result.valid:
        print_success(f"Migrated config from v{current_version} to v{raw.get('version')}")
    else:
        print_error(f"Migration completed but validation failed: {'; '.join(result.errors)}")
        raise typer.Exit(code=1)
