"""Tests for the log command group."""

from __future__ import annotations

import json
from typing import TYPE_CHECKING

from preonic.cli import create_app

if TYPE_CHECKING:
    from pathlib import Path

    from typer.testing import CliRunner


def _write_log(path: Path, lines: list[str]) -> None:
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


class TestLogCommand:
    def test_help(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["log", "--help"])
        assert result.exit_code == 0

    def test_callback_no_subcommand(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["log"])
        assert result.exit_code == 0

    def test_read(self, runner: CliRunner, tmp_path: Path) -> None:
        log_file = tmp_path / "app.log"
        _write_log(
            log_file,
            [
                "2025-01-01 INFO Starting app",
                "2025-01-01 WARNING Low memory",
                "2025-01-01 ERROR Connection failed",
            ],
        )
        app = create_app()
        result = runner.invoke(app, ["log", "read", str(log_file)])
        assert result.exit_code == 0

    def test_read_with_level(self, runner: CliRunner, tmp_path: Path) -> None:
        log_file = tmp_path / "app.log"
        _write_log(
            log_file,
            [
                "2025-01-01 INFO Starting",
                "2025-01-01 ERROR Failed",
                "2025-01-01 INFO Done",
            ],
        )
        app = create_app()
        result = runner.invoke(app, ["log", "read", str(log_file), "-l", "ERROR"])
        assert result.exit_code == 0

    def test_read_nonexistent_fails(self, runner: CliRunner, tmp_path: Path) -> None:
        app = create_app()
        result = runner.invoke(app, ["log", "read", str(tmp_path / "nope.log")])
        assert result.exit_code == 1

    def test_read_json(self, runner: CliRunner, tmp_path: Path) -> None:
        log_file = tmp_path / "app.log"
        _write_log(log_file, ["INFO test", "ERROR fail"])
        app = create_app()
        result = runner.invoke(app, ["--json", "log", "read", str(log_file)])
        assert result.exit_code == 0
        data = json.loads(result.output)
        assert "content" in data

    def test_search(self, runner: CliRunner, tmp_path: Path) -> None:
        log_file = tmp_path / "app.log"
        _write_log(
            log_file,
            [
                "INFO everything ok",
                "ERROR something failed",
                "INFO back to normal",
            ],
        )
        app = create_app()
        result = runner.invoke(app, ["log", "search", str(log_file), "failed"])
        assert result.exit_code == 0

    def test_search_json(self, runner: CliRunner, tmp_path: Path) -> None:
        log_file = tmp_path / "app.log"
        _write_log(log_file, ["INFO hello", "ERROR world"])
        app = create_app()
        result = runner.invoke(app, ["--json", "log", "search", str(log_file), "world"])
        assert result.exit_code == 0
        data = json.loads(result.output)
        assert "matches" in data

    def test_analyze(self, runner: CliRunner, tmp_path: Path) -> None:
        log_file = tmp_path / "app.log"
        _write_log(
            log_file,
            [
                "2025-01-01 10:00:00 INFO started",
                "2025-01-01 10:00:01 WARNING low",
                "2025-01-01 10:00:02 ERROR failed",
                "2025-01-01 10:00:03 INFO recovered",
            ],
        )
        app = create_app()
        result = runner.invoke(app, ["log", "analyze", str(log_file)])
        assert result.exit_code == 0

    def test_analyze_json(self, runner: CliRunner, tmp_path: Path) -> None:
        log_file = tmp_path / "app.log"
        _write_log(log_file, ["INFO a", "ERROR b", "INFO c"])
        app = create_app()
        result = runner.invoke(app, ["--json", "log", "analyze", str(log_file)])
        assert result.exit_code == 0
        data = json.loads(result.output)
        assert "total_lines" in data

    def test_read_with_lines(self, runner: CliRunner, tmp_path: Path) -> None:
        log_file = tmp_path / "app.log"
        lines = [f"Line {i} INFO message {i}" for i in range(100)]
        _write_log(log_file, lines)
        app = create_app()
        result = runner.invoke(app, ["log", "read", str(log_file), "-n", "10"])
        assert result.exit_code == 0
