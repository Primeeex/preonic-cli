"""Shared application context for command execution.

The :class:`AppContext` bundles every resource that commands need into a
single, injectable object.  This eliminates global state and makes every
command independently testable.

Usage inside a Typer command::

    from preonic.core.context import get_context

    @app.command()
    def my_cmd(ctx: typer.Context) -> None:
        app = get_context(ctx)
        app.console.print("Hello from the context!")
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING

from preonic.config import load_config
from preonic.log import get_logger, setup_logging
from preonic.utils.system import get_platform_info

if TYPE_CHECKING:
    import logging

    from rich.console import Console

    from preonic.models.config import Config
    from preonic.utils.system import PlatformInfo

__all__ = [
    "AppContext",
    "get_context",
]


@dataclass
class AppContext:
    """Bundles all resources required by a command."""

    config: Config
    console: Console
    err_console: Console
    logger: logging.Logger
    verbose: bool
    quiet: bool
    json_mode: bool
    dry_run: bool
    working_dir: Path
    platform_info: PlatformInfo


def get_context(
    typer_ctx: object | None = None,
    *,
    verbose: bool = False,
    quiet: bool = False,
    json_mode: bool = False,
    dry_run: bool = False,
    working_dir: Path | None = None,
) -> AppContext:
    """Build an :class:`AppContext` from a Typer context or explicit flags.

    If *typer_ctx* is a :class:`typer.Context` its stored values take
    precedence over the keyword arguments.
    """
    v, q, j, d = verbose, quiet, json_mode, dry_run

    if typer_ctx is not None:
        obj = getattr(typer_ctx, "obj", None) or {}
        v = obj.get("verbose", v)
        q = obj.get("quiet", q)
        j = obj.get("json", j)
        d = obj.get("dry_run", d)

    setup_logging(verbose=v, quiet=q)

    from preonic.formatters.output import console, err_console

    config = load_config().config
    return AppContext(
        config=config,
        console=console,
        err_console=err_console,
        logger=get_logger("command"),
        verbose=v,
        quiet=q,
        json_mode=j,
        dry_run=d,
        working_dir=working_dir or Path.cwd(),
        platform_info=get_platform_info(),
    )
