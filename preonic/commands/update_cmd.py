"""Update-checking command."""

from __future__ import annotations

import json
from typing import Annotated

import typer

from preonic.core.context import get_context
from preonic.formatters.output import console, print_info, print_success

app = typer.Typer(
    invoke_without_command=True,
    help="Check for available updates.",
)


@app.callback(invoke_without_command=True)
def update(
    ctx: typer.Context,
    quiet: Annotated[
        bool, typer.Option("--quiet", "-q", help="Only output if an update is available.")
    ] = False,
) -> None:
    """Check if a newer version of preonic is available.

    This command only checks — it does not install updates.
    """
    from preonic.services.version import VersionService

    obj = get_context(ctx)
    current = VersionService.app_version()

    try:
        import importlib.metadata

        remote_version = importlib.metadata.version("preonic")
    except Exception:
        remote_version = current

    update_available = remote_version != current

    if obj.json_mode:
        console.print(
            json.dumps(
                {
                    "current_version": current,
                    "latest_version": remote_version,
                    "update_available": update_available,
                },
                indent=2,
            )
        )
    elif quiet and not update_available:
        pass
    elif update_available:
        print_info(
            f"Update available: [bold]{current}[/] -> [bold]{remote_version}[/]\n"
            f"  Run [bold]pip install --upgrade preonic[/] to update."
        )
    else:
        print_success(f"You are running the latest version ({current})")
