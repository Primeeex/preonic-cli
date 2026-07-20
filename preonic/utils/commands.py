"""Reusable command helpers for common CLI patterns.

These utilities encapsulate repetitive command logic so individual
command modules stay focused on their specific business rules.
"""

from __future__ import annotations

import time
from functools import wraps
from pathlib import Path
from typing import TYPE_CHECKING, Any, TypeVar

import typer

from preonic.log import get_logger

if TYPE_CHECKING:
    from collections.abc import Callable

__all__ = [
    "confirm_prompt",
    "ensure_path",
    "handle_interrupt",
    "normalize_path",
    "overwrite_prompt",
    "retry",
]

T = TypeVar("T")

log = get_logger(__name__)


def confirm_prompt(
    message: str,
    *,
    default: bool = False,
) -> bool:
    """Prompt the user for confirmation.

    Returns ``True`` if the user confirms, ``False`` otherwise.
    """
    suffix = " [Y/n]: " if default else " [y/N]: "
    try:
        response = input(message + suffix).strip().lower()
    except (EOFError, KeyboardInterrupt):
        return False
    if not response:
        return default
    return response in {"y", "yes"}


def overwrite_prompt(path: Path, *, force: bool = False) -> bool:
    """Ask whether to overwrite an existing file.

    Returns ``True`` if the file should be written. If *force* is ``True``
    the prompt is skipped.
    """
    if force or not path.exists():
        return True
    return confirm_prompt(f"{path} already exists. Overwrite?")


def ensure_path(
    path: str | Path,
    *,
    must_exist: bool = True,
    must_be_writable: bool = False,
) -> Path:
    """Validate and return a :class:`Path`.

    Raises :class:`typer.BadParameter` on validation failure so the error
    integrates naturally with Typer's help output.
    """
    p = Path(path)
    if must_exist and not p.exists():
        raise typer.BadParameter(f"Path does not exist: {p}")
    if must_exist and must_be_writable and not p.parent.exists():
        raise typer.BadParameter(f"Parent directory does not exist: {p.parent}")
    return p


def normalize_path(path: str | Path, base: Path | None = None) -> Path:
    """Resolve a path, optionally relative to *base*."""
    p = Path(path)
    if not p.is_absolute() and base is not None:
        p = base / p
    return p.expanduser().resolve()


def retry[T](
    func: Callable[..., T],
    attempts: int = 3,
    delay: float = 1.0,
    *,
    exceptions: tuple[type[BaseException], ...] = (Exception,),
) -> Callable[..., T]:
    """Retry *func* up to *attempts* times on failure.

    Parameters
    ----------
    func:
        The callable to retry.
    attempts:
        Maximum number of attempts (must be >= 1).
    delay:
        Seconds to wait between retries.
    exceptions:
        Only these exception types trigger a retry.
    """

    @wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> T:
        last_exc: BaseException | None = None
        for attempt in range(1, attempts + 1):
            try:
                return func(*args, **kwargs)
            except exceptions as exc:
                last_exc = exc
                if attempt < attempts:
                    log.debug(
                        "Attempt %d/%d failed: %s. Retrying in %.1fs...",
                        attempt,
                        attempts,
                        exc,
                        delay,
                    )
                    time.sleep(delay)
        raise last_exc  # type: ignore[misc]

    return wrapper


def handle_interrupt[T](func: Callable[..., T]) -> Callable[..., T]:
    """Decorator that converts ``KeyboardInterrupt`` into a clean exit."""

    @wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> T:
        try:
            return func(*args, **kwargs)
        except KeyboardInterrupt:
            raise typer.Exit(code=130) from None

    return wrapper
