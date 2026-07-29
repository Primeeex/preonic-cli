"""Tests for the scheduler command group."""

from __future__ import annotations

from typing import TYPE_CHECKING

from preonic.cli import create_app

if TYPE_CHECKING:
    from typer.testing import CliRunner


class TestSchedulerCommand:
    def test_help(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["scheduler", "--help"])
        assert result.exit_code == 0

    def test_callback_no_subcommand(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["scheduler"])
        assert result.exit_code == 0

    def test_list_empty(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["scheduler", "list"])
        assert result.exit_code == 0

    def test_list_json(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["--json", "scheduler", "list"])
        assert result.exit_code == 0

    def test_add_once(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(
            app, ["scheduler", "add", "echo hello", "--name", "test-job", "--once"]
        )
        assert result.exit_code == 0

    def test_add_cron(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(
            app, ["scheduler", "add", "echo cron", "--name", "cron-job", "--cron", "*/5 * * * *"]
        )
        assert result.exit_code == 0

    def test_add_no_schedule_fails(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["scheduler", "add", "echo hello"])
        assert result.exit_code == 1

    def test_remove_nonexistent_fails(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["scheduler", "remove", "nonexistent-id"])
        assert result.exit_code == 1

    def test_run_nonexistent_fails(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["scheduler", "run", "nonexistent-id"])
        assert result.exit_code == 1

    def test_history(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["scheduler", "history"])
        assert result.exit_code == 0

    def test_history_json(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["--json", "scheduler", "history"])
        assert result.exit_code == 0
