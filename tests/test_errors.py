"""Tests for the error handling framework."""

from __future__ import annotations

from preonic.core.errors import exit_code_for, handle_exception, handle_unexpected
from preonic.exceptions import (
    CommandError,
    ConfigError,
    FilesystemError,
    NetworkError,
    ParseError,
    PlatformError,
    SecurityError,
    UserCancelledError,
    ValidationError,
)


class TestExitCodeFor:
    def test_config_error(self) -> None:
        assert exit_code_for(ConfigError("x")) == 6

    def test_permission_error(self) -> None:
        assert exit_code_for(SecurityError("x")) == 5

    def test_user_cancelled(self) -> None:
        assert exit_code_for(UserCancelledError("x")) == 130

    def test_validation_error(self) -> None:
        assert exit_code_for(ValidationError("x")) == 2

    def test_filesystem_error(self) -> None:
        assert exit_code_for(FilesystemError("x")) == 1

    def test_network_error(self) -> None:
        assert exit_code_for(NetworkError("x")) == 1

    def test_command_error(self) -> None:
        assert exit_code_for(CommandError("x")) == 1

    def test_parse_error(self) -> None:
        assert exit_code_for(ParseError("x")) == 1

    def test_platform_error(self) -> None:
        assert exit_code_for(PlatformError("x")) == 1


class TestHandleException:
    def test_no_crash(self, app_context: object) -> None:  # type: ignore[misc]

        handle_exception(app_context, ConfigError("test error"))

    def test_user_cancelled(self, app_context: object) -> None:  # type: ignore[misc]

        handle_exception(app_context, UserCancelledError("cancelled"))


class TestHandleUnexpected:
    def test_no_crash(self, app_context: object) -> None:  # type: ignore[misc]

        handle_unexpected(app_context, ValueError("unexpected"))
