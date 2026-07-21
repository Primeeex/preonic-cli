"""Dynamic help command — inspects the Typer app for registered commands."""

from __future__ import annotations

import json

import typer

from preonic.core.context import AppContext, get_context
from preonic.formatters.output import console, print_error

app = typer.Typer(
    invoke_without_command=True,
    help="Show detailed help for any command.",
)


@app.callback(invoke_without_command=True)
def _main(
    ctx: typer.Context,
    command: str | None = typer.Argument(None, help="Command to get help for."),
) -> None:
    """Show detailed help for a specific command or list all commands."""
    if ctx.invoked_subcommand is not None:
        return

    obj = get_context(ctx)

    if command is None:
        _show_command_index(obj)
        return

    _show_command_help(command, obj)


def _did_you_mean(unknown: str, candidates: list[str]) -> str | None:
    """Find the closest matching command name."""
    import difflib

    matches = difflib.get_close_matches(unknown, candidates, n=1, cutoff=0.4)
    return matches[0] if matches else None


def _get_commands() -> dict[str, str]:
    from preonic.commands import get_registry

    registry = get_registry()
    return dict(sorted(registry.registered_groups.items()))


def _show_command_index(obj: AppContext) -> None:
    """Display all available commands with descriptions."""
    from rich.panel import Panel
    from rich.table import Table

    commands = _get_commands()

    if obj.json_mode:
        console.print(json.dumps(commands, indent=2))
        return

    table = Table(show_header=True, header_style="bold cyan", box=None)
    table.add_column("Command")
    table.add_column("Description")

    for name, desc in commands.items():
        table.add_row(f"[bold]{name}[/]", desc)

    console.print()
    console.print(Panel(table, title="[bold]Available Commands[/]", border_style="cyan"))
    console.print("\n  Run [cyan]'preonic help <command>'[/] for detailed help on a command.")
    console.print()


def _show_command_help(name: str, obj: AppContext) -> None:
    """Show detailed help for a specific command."""
    commands = _get_commands()

    if obj.json_mode:
        desc: str | None = commands.get(name, "Unknown command")
        console.print(json.dumps({"command": name, "description": desc}, indent=2))
        return

    desc = commands.get(name)
    if desc is None:
        print_error(f"Unknown command: {name}")
        suggestion = _did_you_mean(name, list(commands))
        if suggestion:
            console.print(f"[yellow]Did you mean[/] [bold cyan]{suggestion}[/]?")
        else:
            console.print("Run [cyan]'preonic help'[/] to see available commands.")
        raise typer.Exit(code=1)

    from rich.panel import Panel

    console.print()
    console.print(
        Panel(
            f"[bold]{desc}[/]\n\n"
            f"Run [bold cyan]preonic {name} --help[/] for detailed options and subcommands.",
            title=f"[bold]Help: {name}[/]",
            border_style="cyan",
        )
    )
    console.print()
