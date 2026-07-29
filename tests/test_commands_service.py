"""Tests for the service command group."""

from __future__ import annotations

from typing import TYPE_CHECKING

from preonic.cli import create_app

if TYPE_CHECKING:
    from typer.testing import CliRunner


class TestServiceCommand:
    def test_help(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["service", "--help"])
        assert result.exit_code == 0

    def test_callback_no_subcommand(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["service"])
        assert result.exit_code == 0

    def test_list(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["service", "list"])
        assert result.exit_code == 0

    def test_list_json(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["--json", "service", "list"])
        assert result.exit_code == 0

    def test_list_filter(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["service", "list", "--filter", "running"])
        assert result.exit_code == 0
