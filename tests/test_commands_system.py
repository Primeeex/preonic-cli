"""Tests for system commands."""

from __future__ import annotations

from typing import TYPE_CHECKING

from preonic.cli import create_app

if TYPE_CHECKING:
    from typer.testing import CliRunner


class TestSystemCommand:
    def test_help(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["system", "--help"])
        assert result.exit_code == 0

    def test_callback_no_subcommand(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["system"])
        assert result.exit_code == 0
        assert "preonic system --help" in result.output

    def test_info(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["system", "info"])
        assert result.exit_code == 0
        assert "OS" in result.output

    def test_info_json(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["--json", "system", "info"])
        assert result.exit_code == 0
        assert '"os"' in result.output

    def test_resources(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["system", "resources"])
        assert result.exit_code == 0

    def test_resources_json(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["--json", "system", "resources"])
        assert result.exit_code == 0
        assert '"cpu_percent"' in result.output

    def test_hardware(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["system", "hardware"])
        assert result.exit_code == 0

    def test_hardware_json(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["--json", "system", "hardware"])
        assert result.exit_code == 0

    def test_processes(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["system", "processes"])
        assert result.exit_code == 0
        assert "PID" in result.output

    def test_processes_json(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["--json", "system", "processes"])
        assert result.exit_code == 0

    def test_processes_search(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["system", "processes", "--search", "python"])
        assert result.exit_code == 0

    def test_processes_limit(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["system", "processes", "--limit", "5"])
        assert result.exit_code == 0

    def test_environment(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["system", "environment"])
        assert result.exit_code == 0
        assert "PATH" in result.output or "HOME" in result.output

    def test_environment_json(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["--json", "system", "environment"])
        assert result.exit_code == 0

    def test_monitor_json(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["--json", "system", "monitor"])
        assert result.exit_code == 0
        assert '"cpu_percent"' in result.output

    def test_uptime(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["system", "uptime"])
        assert result.exit_code == 0
        assert "Uptime" in result.output or "uptime" in result.output

    def test_uptime_json(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["--json", "system", "uptime"])
        assert result.exit_code == 0
