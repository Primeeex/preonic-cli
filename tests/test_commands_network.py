"""Tests for network commands."""

from __future__ import annotations

from typing import TYPE_CHECKING

from preonic.cli import create_app

if TYPE_CHECKING:
    from typer.testing import CliRunner


class TestNetworkCommand:
    def test_help(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["network", "--help"])
        assert result.exit_code == 0

    def test_callback_no_subcommand(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["network"])
        assert result.exit_code == 0
        assert "preonic network --help" in result.output

    def test_ip(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["network", "ip"])
        assert result.exit_code == 0
        assert "Local IP" in result.output

    def test_ip_json(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["--json", "network", "ip"])
        assert result.exit_code == 0
        assert '"local_ip"' in result.output

    def test_dns_localhost(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["network", "dns", "localhost"])
        assert result.exit_code == 0

    def test_dns_json(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["--json", "network", "dns", "localhost"])
        assert result.exit_code == 0

    def test_dns_mx(self, runner: CliRunner) -> None:
        app = create_app()
        # This will show no records since we don't have dnspython mock in CLI test
        result = runner.invoke(app, ["network", "dns", "localhost", "--type", "MX"])
        assert result.exit_code == 0

    def test_dns_ptr(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["network", "dns", "127.0.0.1", "--type", "PTR"])
        assert result.exit_code == 0

    def test_interfaces(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["network", "interfaces"])
        assert result.exit_code == 0

    def test_interfaces_json(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["--json", "network", "interfaces"])
        assert result.exit_code == 0

    def test_latency_help(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["network", "latency", "--help"])
        assert result.exit_code == 0

    def test_latency_localhost(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(
            app, ["network", "latency", "localhost", "--count", "1", "--timeout", "2"]
        )
        assert result.exit_code in (0, 1)
