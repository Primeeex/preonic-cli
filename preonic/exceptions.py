"""Application exception hierarchy.

Every exception in the hierarchy inherits from :class:`PreonicError` so that
the top-level error handler can catch them uniformly.
"""

from __future__ import annotations

from preonic.models.results import ExitCode

__all__ = [
    "CommandError",
    "ConfigError",
    "FilesystemError",
    "NetworkError",
    "ParseError",
    "PlatformError",
    "PreonicError",
    "SecurityError",
    "UserCancelledError",
    "ValidationError",
]


class PreonicError(Exception):
    """Base exception for all preonic errors."""

    exit_code: ExitCode = ExitCode.GENERAL_ERROR

    def __init__(self, message: str) -> None:
        self.message = message
        super().__init__(message)


class ConfigError(PreonicError):
    """Raised for configuration-related failures."""

    exit_code = ExitCode.CONFIG_ERROR


class CommandError(PreonicError):
    """Raised when a command fails during execution."""


class ValidationError(PreonicError):
    """Raised when input validation fails."""


class FilesystemError(PreonicError):
    """Raised for file system operation failures."""


class NetworkError(PreonicError):
    """Raised for network-related failures."""


class ParseError(PreonicError):
    """Raised when parsing input data fails."""


class PlatformError(PreonicError):
    """Raised for unsupported platform or missing system capabilities."""


class SecurityError(PreonicError):
    """Raised for permission or security constraint violations."""

    exit_code = ExitCode.PERMISSION_DENIED


class UserCancelledError(PreonicError):
    """Raised when the user explicitly cancels an operation."""

    exit_code = ExitCode.USER_CANCELLED
