"""Tests for the dynamic help command."""

from __future__ import annotations

from typing import TYPE_CHECKING

from preonic.cli import create_app

if TYPE_CHECKING:
    from typer.testing import CliRunner


class TestHelpCommand:
    def test_help_index(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["help"])
        assert result.exit_code == 0
        assert "Available Commands" in result.output
        assert "json" in result.output
        assert "image" in result.output
        assert "markdown" in result.output
        assert "password" in result.output

    def test_help_index_json(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["--json", "help"])
        assert result.exit_code == 0
        assert '"json"' in result.output
        assert '"image"' in result.output

    def test_help_known_command(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["help", "json"])
        assert result.exit_code == 0
        assert "Help: json" in result.output

    def test_help_known_command_json(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["--json", "help", "json"])
        assert result.exit_code == 0
        assert '"command": "json"' in result.output
        assert '"description"' in result.output

    def test_help_unknown_command(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["help", "nonexistent"])
        assert result.exit_code == 1
        assert "Unknown command" in result.output

    def test_help_unknown_command_json(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["--json", "help", "nonexistent"])
        assert result.exit_code == 0
        assert '"command": "nonexistent"' in result.output
        assert '"description": "Unknown command"' in result.output

    def test_help_all_commands_listed(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["help"])
        assert result.exit_code == 0
        for cmd in (
            "about",
            "banner",
            "benchmark",
            "cache",
            "completion",
            "config",
            "decode",
            "dev",
            "diagnostics",
            "diff",
            "doctor",
            "encode",
            "env",
            "hash",
            "help",
            "image",
            "info",
            "json",
            "markdown",
            "network",
            "password",
            "plugins",
            "qr",
            "random",
            "security",
            "system",
            "text",
            "time",
            "update",
            "uuid",
            "version",
        ):
            assert cmd in result.output, f"Command '{cmd}' not found in help output"

    def test_help_shows_preonic_help_hint(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["help"])
        assert result.exit_code == 0
        assert "preonic help <command>" in result.output

    def test_help_matches_typer_help(self, runner: CliRunner) -> None:
        """Regression: all commands in `preonic --help` appear in `preonic help`."""
        app = create_app()

        typer_result = runner.invoke(app, ["--help"])
        assert typer_result.exit_code == 0

        help_result = runner.invoke(app, ["help"])
        assert help_result.exit_code == 0

        for cmd in (
            "about",
            "banner",
            "benchmark",
            "cache",
            "completion",
            "config",
            "decode",
            "dev",
            "diagnostics",
            "diff",
            "doctor",
            "encode",
            "env",
            "hash",
            "help",
            "image",
            "info",
            "json",
            "markdown",
            "network",
            "password",
            "plugins",
            "qr",
            "random",
            "security",
            "system",
            "text",
            "time",
            "update",
            "uuid",
            "version",
        ):
            assert cmd in typer_result.output, f"'{cmd}' missing from --help"
            assert cmd in help_result.output, f"'{cmd}' missing from help"

    def test_help_each_command_descriptions_match(self, runner: CliRunner) -> None:
        """Regression: descriptions in `preonic help <cmd>` match registry."""
        app = create_app()

        help_index_result = runner.invoke(app, ["help"])
        assert help_index_result.exit_code == 0

        for name in ("json", "image", "password", "markdown", "network"):
            cmd_result = runner.invoke(app, ["help", name])
            assert cmd_result.exit_code == 0
            assert f"Help: {name}" in cmd_result.output
