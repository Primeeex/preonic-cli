"""Centralized error handling for consistent CLI output.

Usage::

    from preonic.core.errors import handle_exception
    from preonic.core.context import get_context

    try:
        do_work()
    except PreonicError as exc:
        handle_exception(get_context(typer_ctx), exc)
        raise typer.Exit(code=exc.exit_code)
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from preonic.exceptions import (
    CommandError,
    ConfigError,
    FilesystemError,
    NetworkError,
    ParseError,
    PlatformError,
    PreonicError,
    SecurityError,
    UserCancelledError,
    ValidationError,
)

if TYPE_CHECKING:
    from preonic.core.context import AppContext

__all__ = [
    "handle_exception",
]

_EXIT_CODE_MAP: dict[type[PreonicError], int] = {
    ConfigError: 6,
    FilesystemError: 1,
    NetworkError: 1,
    ParseError: 1,
    PlatformError: 1,
    SecurityError: 5,
    UserCancelledError: 130,
    ValidationError: 2,
    CommandError: 1,
}


def handle_exception(ctx: AppContext, exc: PreonicError) -> None:
    """Display a user-facing error message and log the traceback if verbose."""
    from preonic.formatters.output import err_console

    severity = _severity_label(type(exc))
    err_console.print(f"[bold red]{severity}:[/] {exc.message}")

    if ctx.verbose:
        import traceback

        err_console.print(f"[dim]{traceback.format_exc()}[/]")


def handle_unexpected(ctx: AppContext, exc: BaseException) -> None:
    """Handle an unexpected (non-Preonic) exception."""
    from preonic.formatters.output import err_console

    err_console.print(f"[bold red]error:[/] {type(exc).__name__}: {exc}")

    if ctx.verbose:
        import traceback

        err_console.print(f"[dim]{traceback.format_exc()}[/]")


def _severity_label(exc_type: type) -> str:
    if issubclass(exc_type, ValidationError):
        return "validation error"
    if issubclass(exc_type, ConfigError):
        return "config error"
    if issubclass(exc_type, FilesystemError):
        return "filesystem error"
    if issubclass(exc_type, NetworkError):
        return "network error"
    if issubclass(exc_type, SecurityError):
        return "permission denied"
    if issubclass(exc_type, UserCancelledError):
        return "cancelled"
    if issubclass(exc_type, PlatformError):
        return "platform error"
    if issubclass(exc_type, ParseError):
        return "parse error"
    return "error"


def exit_code_for(exc: PreonicError) -> int:
    """Return the process exit code for a given exception type."""
    for cls in type(exc).__mro__:
        if cls in _EXIT_CODE_MAP:
            return _EXIT_CODE_MAP[cls]
    return 1
