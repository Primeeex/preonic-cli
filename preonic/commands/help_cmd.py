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

_COMMANDS: dict[str, str] = {
    "about": "Show project information and credits",
    "banner": "Display the application banner",
    "cache": "Manage the preonic cache directory",
    "completion": "Generate shell completion scripts",
    "config": "Manage preonic configuration",
    "dev": "Developer utilities: UUID, hash, base64, timestamp, regex, gitignore",
    "diagnostics": "Run the diagnostic framework",
    "doctor": "Check system health and diagnose configuration issues",
    "help": "Show detailed help for any command",
    "image": "Compress, convert, and inspect images",
    "info": "Display system and application information",
    "json": "Manipulate JSON data",
    "system": "System information, monitoring, and hardware detection",
    "markdown": "Convert, preview, and analyze Markdown",
    "network": "Network diagnostics: ping, DNS, IP, ports, interfaces",
    "password": "Generate and analyze passwords",
    "plugins": "Manage preonic plugins",
    "security": "Security tools: entropy, hash, tokens, encryption, audit",
    "text": "Manipulate and transform text",
    "update": "Check for available updates",
    "version": "Show version and environment information",
}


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


def _show_command_index(json_mode: bool) -> None:
    if json_mode:
        console.print(json.dumps(_COMMANDS, indent=2))
    else:
        from rich.panel import Panel
        from rich.table import Table

        table = Table(show_header=True, header_style="bold cyan", box=None)
        table.add_column("Command")
        table.add_column("Description")

        for name in sorted(_COMMANDS):
            table.add_row(f"[bold]{name}[/]", _COMMANDS[name])

        console.print()
        console.print(Panel(table, title="[bold]Available Commands[/]", border_style="cyan"))
        console.print("\n  Run [cyan]'preonic help <command>'[/] for detailed help on a command.")
        console.print()


def _show_command_help(name: str, json_mode: bool) -> None:
    if json_mode:
        console.print(
            json.dumps(
                {"command": name, "description": _COMMANDS.get(name, "Unknown command")}, indent=2
            )
        )
    else:
        from rich.panel import Panel

        desc = _COMMANDS.get(name)
        if desc is None:
            console.print(f"[red]Unknown command: {name}[/]")
            return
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
