"""Tests for doctor commands including the new repair subcommand."""

from __future__ import annotations

from typing import TYPE_CHECKING

from preonic.cli import create_app

if TYPE_CHECKING:
    from typer.testing import CliRunner


class TestDoctorRepair:
    def test_help(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["doctor", "repair", "--help"])
        assert result.exit_code == 0

    def test_repair_cache(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["doctor", "repair", "--cache"])
        assert result.exit_code == 0

    def test_repair_all(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["doctor", "repair", "--all"])
        assert result.exit_code == 0

    def test_repair_json(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["--json", "doctor", "repair", "--all"])
        assert result.exit_code == 0
