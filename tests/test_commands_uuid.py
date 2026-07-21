"""Tests for uuid commands including the new validate subcommand."""

from __future__ import annotations

from typing import TYPE_CHECKING

from preonic.cli import create_app

if TYPE_CHECKING:
    from typer.testing import CliRunner


class TestUuidValidate:
    def test_help(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["uuid", "validate", "--help"])
        assert result.exit_code == 0

    def test_valid_uuid_v4(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["uuid", "validate", "550e8400-e29b-41d4-a716-446655440000"])
        assert result.exit_code == 0
        assert "valid" in result.output.lower()

    def test_valid_uuid_v1(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["uuid", "validate", "f47ac10b-58cc-11e2-8b2c-0026b977e8b3"])
        assert result.exit_code == 0
        assert "valid" in result.output.lower()

    def test_invalid_uuid(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["uuid", "validate", "not-a-uuid"])
        assert result.exit_code != 0
        assert "invalid" in result.output.lower()

    def test_empty_string(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["uuid", "validate", ""])
        assert result.exit_code != 0

    def test_json_mode(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(
            app, ["--json", "uuid", "validate", "550e8400-e29b-41d4-a716-446655440000"]
        )
        assert result.exit_code == 0
        assert "valid" in result.output.lower()
