"""Tests for random commands including the new password subcommand."""

from __future__ import annotations

from typing import TYPE_CHECKING

from preonic.cli import create_app

if TYPE_CHECKING:
    from typer.testing import CliRunner


class TestRandomPassword:
    def test_help(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["random", "password", "--help"])
        assert result.exit_code == 0

    def test_generate_default(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["random", "password"])
        assert result.exit_code == 0

    def test_generate_with_options(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(
            app, ["random", "password", "--length", "12", "--no-symbols", "--count", "3"]
        )
        assert result.exit_code == 0

    def test_generate_json(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["--json", "random", "password"])
        assert result.exit_code == 0
        assert "passwords" in result.output
