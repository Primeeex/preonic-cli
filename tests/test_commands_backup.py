"""Tests for the backup command group."""

from __future__ import annotations

import json
from typing import TYPE_CHECKING

from preonic.cli import create_app

if TYPE_CHECKING:
    from pathlib import Path

    from typer.testing import CliRunner


class TestBackupCommand:
    def test_help(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["backup", "--help"])
        assert result.exit_code == 0

    def test_callback_no_subcommand(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["backup"])
        assert result.exit_code == 0

    def test_list_empty(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["backup", "list"])
        assert result.exit_code == 0

    def test_list_json(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["--json", "backup", "list"])
        assert result.exit_code == 0

    def test_create_and_list(self, runner: CliRunner, tmp_path: Path) -> None:
        src = tmp_path / "src"
        src.mkdir()
        (src / "file.txt").write_text("hello", encoding="utf-8")

        app = create_app()
        result = runner.invoke(
            app,
            ["backup", "create", str(src), "-n", "test-backup"],
        )
        assert result.exit_code == 0
        assert "created" in result.output.lower() or "backup" in result.output.lower()

    def test_create_json(self, runner: CliRunner, tmp_path: Path) -> None:
        src = tmp_path / "src"
        src.mkdir()
        (src / "file.txt").write_text("hello", encoding="utf-8")

        app = create_app()
        result = runner.invoke(app, ["--json", "backup", "create", str(src), "-n", "test-json"])
        assert result.exit_code == 0
        data = json.loads(result.output)
        assert "id" in data

    def test_create_with_exclude(self, runner: CliRunner, tmp_path: Path) -> None:
        src = tmp_path / "src"
        src.mkdir()
        (src / "keep.txt").write_text("keep", encoding="utf-8")
        (src / "skip.log").write_text("skip", encoding="utf-8")

        app = create_app()
        result = runner.invoke(
            app,
            ["backup", "create", str(src), "-n", "excl", "-x", "*.log"],
        )
        assert result.exit_code == 0

    def test_verify_nonexistent_fails(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["backup", "verify", "nope-id"])
        assert result.exit_code == 1

    def test_delete_nonexistent_fails(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["backup", "delete", "nope-id"])
        assert result.exit_code == 1

    def test_create_backup_dir(self, runner: CliRunner, tmp_path: Path) -> None:
        src = tmp_path / "src"
        src.mkdir()
        (src / "a.txt").write_text("a", encoding="utf-8")
        (src / "b.txt").write_text("b", encoding="utf-8")

        app = create_app()
        result = runner.invoke(app, ["backup", "create", str(src), "-n", "multi-file"])
        assert result.exit_code == 0
