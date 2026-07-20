"""Tests for the main entry point."""

from __future__ import annotations

from typing import TYPE_CHECKING

from preonic import __version__
from preonic.cli import create_app

if TYPE_CHECKING:
    from typer.testing import CliRunner


class TestCliEntryPoint:
    """Tests for the top-level :func:`cli` entry point."""

    def test_runs_without_error(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, [])
        assert result.exit_code == 0

    def test_version_flag(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["--version"])
        assert result.exit_code == 0
        assert __version__ in result.output

    def test_help_flag(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["--help"])
        assert result.exit_code == 0
        assert "preonic" in result.output.lower()
