"""Tests for the monitor command group."""

from __future__ import annotations

import json
from typing import TYPE_CHECKING

from preonic.cli import create_app

if TYPE_CHECKING:
    from typer.testing import CliRunner


class TestMonitorCommand:
    def test_help(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["monitor", "--help"])
        assert result.exit_code == 0

    def test_callback_no_subcommand(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["monitor"])
        assert result.exit_code == 0

    def test_system_json(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["--json", "monitor", "system", "-n", "1"])
        assert result.exit_code == 0
        data = json.loads(result.output)
        assert "cpu_percent" in data

    def test_cpu_json(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["--json", "monitor", "cpu", "-n", "1"])
        assert result.exit_code == 0
        data = json.loads(result.output)
        assert "overall_percent" in data or "core_count" in data

    def test_memory_json(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["--json", "monitor", "memory", "-n", "1"])
        assert result.exit_code == 0
        data = json.loads(result.output)
        assert "virtual" in data or "swap" in data

    def test_disk_json(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["--json", "monitor", "disk", "-n", "1"])
        assert result.exit_code == 0
        data = json.loads(result.output)
        assert "partitions" in data

    def test_network_json(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["--json", "monitor", "network", "-n", "1"])
        assert result.exit_code == 0
        data = json.loads(result.output)
        assert "bytes_sent" in data or "interfaces" in data
