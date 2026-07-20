"""CLI application — Typer app creation and command registration."""

from __future__ import annotations

from typing import Annotated

import typer

from preonic import __version__
from preonic.constants import APP_NAME
from preonic.formatters.output import console
from preonic.log import get_logger, setup_logging

log = get_logger(__name__)

BANNER = r"""[bold cyan]
██████╗ ██████╗ ███████╗ ██████╗ ███╗   ██╗██╗ ██████╗
██╔══██╗██╔══██╗██╔════╝██╔═══██╗████╗  ██║██║██╔════╝
██████╔╝██████╔╝█████╗  ██║   ██║██╔██╗ ██║██║██║
██╔═══╝ ██╔══██╗██╔══╝  ██║   ██║██║╚██╗██║██║██║
██║     ██║  ██║███████╗╚██████╔╝██║ ╚████║██║╚██████╗
╚═╝     ╚═╝  ╚═╝╚══════╝ ╚═════╝ ╚═╝  ╚═══╝╚═╝ ╚═════╝
                 C L I
[/][dim]  Modern CLI Toolkit v{version}[/]"""


def _version_callback(value: bool) -> None:
    if value:
        console.print(f"{APP_NAME} {__version__}")
        raise typer.Exit()


def create_app() -> typer.Typer:
    """Build and return the root Typer application."""
    app = typer.Typer(
        name=APP_NAME,
        help="A modern command-line toolkit for everyday tasks.",
        rich_markup_mode="rich",
        add_completion=False,
        invoke_without_command=True,
        epilog="[dim]Run 'preonic <command> --help' for more information on a command.[/]",
    )

    @app.callback(invoke_without_command=True)
    def _root_callback(
        ctx: typer.Context,
        version: Annotated[
            bool,
            typer.Option(
                "--version",
                "-v",
                help="Show version and exit.",
                callback=_version_callback,
                is_eager=True,
            ),
        ] = False,
        verbose: Annotated[
            bool,
            typer.Option("--verbose", "-V", help="Enable verbose (debug) output."),
        ] = False,
        quiet: Annotated[
            bool,
            typer.Option("--quiet", "-q", help="Suppress non-essential output."),
        ] = False,
        json_output: Annotated[
            bool,
            typer.Option("--json", "-j", help="Output results as JSON."),
        ] = False,
    ) -> None:
        ctx.ensure_object(dict)
        ctx.obj["verbose"] = verbose
        ctx.obj["quiet"] = quiet
        ctx.obj["json"] = json_output

        setup_logging(verbose=verbose, quiet=quiet)

        if ctx.invoked_subcommand is None and not version:
            console.print(BANNER.format(version=__version__))
            console.print("\nUse [bold cyan]preonic --help[/] to see available commands.\n")

    from preonic.commands import register_all_commands

    register_all_commands(app)
    return app
