"""Version information command."""

from __future__ import annotations

import json
from typing import Annotated

import typer

from preonic.core.context import get_context
from preonic.formatters.output import console

app = typer.Typer(invoke_without_command=True, help="Show version and environment information.")


@app.callback(invoke_without_command=True)
def _version_callback(
    ctx: typer.Context,
    short: Annotated[
        bool, typer.Option("--short", "-s", help="Show only the version number.")
    ] = False,
) -> None:
    from preonic.services.version import VersionService

    obj = get_context(ctx)

    if ctx.invoked_subcommand is not None:
        return

    if short:
        if obj.json_mode:
            console.print(json.dumps({"version": VersionService.app_version()}, indent=2))
        else:
            console.print(VersionService.app_version())
        return

    if obj.json_mode:
        info = VersionService.full_info()
        console.print(json.dumps(info, indent=2, default=str))
    else:
        from rich.panel import Panel
        from rich.table import Table

        info = VersionService.full_info()
        table = Table(show_header=False, box=None, padding=(0, 2))
        table.add_column("Key", style="bold cyan")
        table.add_column("Value")

        table.add_row("Version", info["app_version"])
        table.add_row(
            "Python",
            f"{info['python_version']} ({info['python_full_version'].split()[1] if ' ' in str(info['python_full_version']) else ''})",
        )
        table.add_row("Platform", str(info["platform"]))
        table.add_row("Install", str(info["install_path"]))
        table.add_row("Config", str(info["config_path"]))

        if info.get("git_commit"):
            table.add_row("Git", str(info["git_commit"]))

        deps = info.get("dependencies", {})
        if deps:
            for name, ver in deps.items():
                table.add_row(f"  {name}", str(ver))

        console.print(Panel(table, title="[bold]Version Information[/]", border_style="cyan"))
