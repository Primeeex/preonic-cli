"""About command — project information and credits."""

from __future__ import annotations

import json

import typer

from preonic.core.context import get_context
from preonic.formatters.output import console

app = typer.Typer(
    invoke_without_command=True,
    help="Show project information and credits.",
)


LOGO = r"""[bold cyan]
██████╗ ██████╗ ███████╗ ██████╗ ███╗   ██╗██╗ ██████╗
██╔══██╗██╔══██╗██╔════╝██╔═══██╗████╗  ██║██║██╔════╝
██████╔╝██████╔╝█████╗  ██║   ██║██╔██╗ ██║██║██║
██╔═══╝ ██╔══██╗██╔══╝  ██║   ██║██║╚██╗██║██║██║
██║     ██║  ██║███████╗╚██████╔╝██║ ╚████║██║╚██████╗
╚═╝     ╚═╝  ╚═╝╚══════╝ ╚═════╝ ╚═╝  ╚═══╝╚═╝ ╚═════╝
                 C L I
[/]"""


@app.callback(invoke_without_command=True)
def about(
    ctx: typer.Context,
) -> None:
    """Display project information and runtime details."""
    from preonic.services.metadata import MetadataService
    from preonic.services.version import VersionService

    obj = get_context(ctx)

    if obj.json_mode:
        data = {
            "metadata": MetadataService.all_info(),
            "runtime": {
                "python": VersionService.python_short_version(),
                "platform": VersionService.platform_string(),
                "install_path": VersionService.install_path(),
            },
        }
        console.print(json.dumps(data, indent=2, default=str))
        return

    from rich.panel import Panel
    from rich.table import Table

    meta = MetadataService.all_info()
    urls = meta.get("urls", {})

    table = Table(show_header=False, box=None, padding=(0, 2))
    table.add_column("Key", style="bold cyan")
    table.add_column("Value")

    table.add_row("Name", meta["name"])
    table.add_row("Version", meta["version"])
    table.add_row("Description", meta["description"])
    table.add_row("License", meta["license"])
    table.add_row("Author", meta["author"])

    table.add_row("", "")
    table.add_row("Python", VersionService.python_short_version())
    table.add_row("Platform", VersionService.platform_string())

    if urls.get("Repository"):
        table.add_row("Repository", urls["Repository"])
    if urls.get("Documentation"):
        table.add_row("Documentation", urls["Documentation"])
    if urls.get("Issues"):
        table.add_row("Issues", urls["Issues"])

    console.print()
    console.print(LOGO)
    console.print(Panel(table, title="[bold]About preonic[/]", border_style="cyan"))
    console.print()
