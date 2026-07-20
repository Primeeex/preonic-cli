"""System information command."""

from __future__ import annotations

import typer

from preonic import __version__
from preonic.formatters.output import console

app = typer.Typer(
    invoke_without_command=True,
    help="Display system and application information.",
)


@app.callback(invoke_without_command=True)
def info() -> None:
    """Display system and application information."""
    from rich.panel import Panel
    from rich.table import Table

    from preonic.utils.paths import get_cache_dir, get_config_dir, get_data_dir, get_log_dir
    from preonic.utils.system import get_platform_info

    plat = get_platform_info()

    table = Table(show_header=False, box=None, padding=(0, 2))
    table.add_column("Key", style="bold cyan")
    table.add_column("Value")

    table.add_row("Version", __version__)
    table.add_row("Python", f"{plat['python_version']} ({plat['python_implementation']})")
    table.add_row("Platform", f"{plat['system']} {plat['release']}")
    table.add_row("Architecture", plat["machine"])
    table.add_row("Config", str(get_config_dir()))
    table.add_row("Data", str(get_data_dir()))
    table.add_row("Cache", str(get_cache_dir()))
    table.add_row("Logs", str(get_log_dir()))

    panel = Panel(table, title="[bold]System Information[/]", border_style="cyan")
    console.print(panel)
