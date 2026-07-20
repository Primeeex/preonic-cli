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
        assert "Manipulate JSON data" in result.output

    def test_help_known_command_json(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["--json", "help", "json"])
        assert result.exit_code == 0
        assert '"command": "json"' in result.output
        assert '"description"' in result.output

    def test_help_unknown_command(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["help", "nonexistent"])
        assert result.exit_code == 0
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
            "cache",
            "completion",
            "config",
            "dev",
            "diagnostics",
            "doctor",
            "help",
            "image",
            "info",
            "json",
            "markdown",
            "password",
            "plugins",
            "text",
            "update",
            "version",
        ):
            assert cmd in result.output

    def test_help_shows_preonic_help_hint(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["help"])
        assert result.exit_code == 0
        assert "preonic help <command>" in result.output
