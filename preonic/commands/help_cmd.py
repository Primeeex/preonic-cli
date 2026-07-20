"""Advanced help command — searchable, detailed command information."""

from __future__ import annotations

import json
from typing import Annotated

import typer

from preonic.core.context import get_context
from preonic.formatters.output import console

app = typer.Typer(
    invoke_without_command=True,
    help="Show detailed help for any command.",
)


@app.callback(invoke_without_command=True)
def _main(
    ctx: typer.Context,
    command: Annotated[str | None, typer.Argument(help="Command to get help for.")] = None,
) -> None:
    """Show detailed help for a specific command or list all commands."""
    if ctx.invoked_subcommand is not None:
        return

    obj = get_context(ctx)

    if command is None:
        _show_command_index(obj.json_mode)
        return

    _show_command_help(command, obj.json_mode)


def _get_all_commands() -> dict[str, dict[str, str]]:
    from preonic.cli import create_app
    app_instance = create_app()
    commands: dict[str, dict[str, str]] = {}
    for cmd_name, cmd_info in app_instance.registered_groups.items() if hasattr(app_instance, "registered_groups") else {}.items():
        commands[cmd_name] = {"help": cmd_info, "group": "builtin"}
    for cmd in getattr(app_instance, "_typer_instance", app_instance).registered_commands if hasattr(getattr(app_instance, "_typer_instance", app_instance), "registered_commands") else []:
        commands[cmd.name] = {"help": cmd.help or "", "group": "builtin"}
    return commands


def _show_command_index(json_mode: bool) -> None:
    commands = _get_all_commands()
    if json_mode:
        console.print(json.dumps(commands, indent=2))
    else:
        from rich.panel import Panel
        from rich.table import Table

        table = Table(show_header=True, header_style="bold cyan", box=None)
        table.add_column("Command")
        table.add_column("Description")

        for name in sorted(commands):
            info = commands[name]
            table.add_row(f"[bold]{name}[/]", info.get("help", ""))

        console.print()
        console.print(Panel(table, title="[bold]Available Commands[/]", border_style="cyan"))
        console.print("\n  Run [cyan]'preonic help <command>'[/] for detailed help on a command.")
        console.print()


def _show_command_help(name: str, json_mode: bool) -> None:
    from preonic.cli import create_app
    app_instance = create_app()

    if json_mode:
        console.print(json.dumps({"command": name, "help": "See --help for details"}, indent=2))
    else:
        from rich.panel import Panel
        console.print()
        console.print(
            Panel(
                f"Run [bold cyan]preonic {name} --help[/] for detailed information about "
                f"the [bold]{name}[/] command and its subcommands.",
                title=f"[bold]Help: {name}[/]",
                border_style="cyan",
            )
        )
        console.print()
