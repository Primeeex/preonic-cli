"""Tests for cache commands including the new clean subcommand with --expired."""

from __future__ import annotations

from typing import TYPE_CHECKING

from preonic.cli import create_app

if TYPE_CHECKING:
    from typer.testing import CliRunner


class TestCacheClean:
    def test_help(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["cache", "clean", "--help"])
        assert result.exit_code == 0

    def test_clean_expired(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["cache", "clean", "--expired"])
        assert result.exit_code == 0

    def test_clean_all(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["cache", "clean", "--all"])
        assert result.exit_code == 0

    def test_clean_json(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["--json", "cache", "clean", "--all"])
        assert result.exit_code == 0
