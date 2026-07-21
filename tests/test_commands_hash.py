"""Tests for hash commands including the new directory subcommand."""

from __future__ import annotations

from typing import TYPE_CHECKING

from preonic.cli import create_app

if TYPE_CHECKING:
    from pathlib import Path

    from typer.testing import CliRunner


class TestHashDirectory:
    def test_help(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["hash", "directory", "--help"])
        assert result.exit_code == 0

    def test_directory_hashing(self, runner: CliRunner, tmp_path: Path) -> None:
        (tmp_path / "a.txt").write_text("hello", encoding="utf-8")
        (tmp_path / "b.txt").write_text("world", encoding="utf-8")

        app = create_app()
        result = runner.invoke(app, ["hash", "directory", str(tmp_path)])
        assert result.exit_code == 0
        assert "a.txt" in result.output
        assert "b.txt" in result.output

    def test_directory_json_mode(self, runner: CliRunner, tmp_path: Path) -> None:
        (tmp_path / "test.txt").write_text("data", encoding="utf-8")

        app = create_app()
        result = runner.invoke(app, ["--json", "hash", "directory", str(tmp_path)])
        assert result.exit_code == 0

    def test_nonexistent_directory(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["hash", "directory", "/nonexistent/path"])
        assert result.exit_code != 0
