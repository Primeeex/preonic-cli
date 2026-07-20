"""Tests for the CLI application."""

from __future__ import annotations

from typing import TYPE_CHECKING

from preonic import __version__
from preonic.cli import create_app

if TYPE_CHECKING:
    from typer.testing import CliRunner


class TestRootCallback:
    """Tests for the root CLI callback and global options."""

    def test_help_exits_cleanly(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["--help"])
        assert result.exit_code == 0
        assert "Modern CLI Toolkit" in result.output or "preonic" in result.output.lower()

    def test_version_flag(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["--version"])
        assert result.exit_code == 0
        assert __version__ in result.output

    def test_no_args_shows_banner(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, [])
        assert result.exit_code == 0
        assert __version__ in result.output

    def test_unknown_option_returns_error(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["--nonexistent"])
        assert result.exit_code != 0


class TestBannerCommand:
    """Tests for the ``banner`` subcommand."""

    def test_banner_shows_version(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["banner"])
        assert result.exit_code == 0
        assert __version__ in result.output


class TestInfoCommand:
    """Tests for the ``info`` subcommand."""

    def test_info_shows_version(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["info"])
        assert result.exit_code == 0
        assert __version__ in result.output

    def test_info_shows_platform(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["info"])
        assert result.exit_code == 0
        assert "Python" in result.output

    def test_info_help(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["info", "--help"])
        assert result.exit_code == 0
        assert "Display" in result.output or "info" in result.output.lower()


class TestDoctorCommand:
    """Tests for the ``doctor`` subcommand."""

    def test_doctor_passes_on_healthy_system(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["doctor"])
        assert result.exit_code == 0
        assert "All checks passed" in result.output

    def test_doctor_verbose_shows_detail(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["doctor", "--verbose"])
        assert result.exit_code == 0
        assert "All checks passed" in result.output

    def test_doctor_help(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["doctor", "--help"])
        assert result.exit_code == 0
        assert "Check" in result.output or "doctor" in result.output.lower()
