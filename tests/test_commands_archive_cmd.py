"""Tests for the archive command group."""

from __future__ import annotations

import json
from typing import TYPE_CHECKING

from preonic.cli import create_app

if TYPE_CHECKING:
    from pathlib import Path

    from typer.testing import CliRunner


class TestArchiveZipUnzip:
    def test_zip_and_unzip(self, runner: CliRunner, tmp_path: Path) -> None:
        src = tmp_path / "src"
        src.mkdir()
        (src / "a.txt").write_text("alpha", encoding="utf-8")
        (src / "b.txt").write_text("beta", encoding="utf-8")

        archive = tmp_path / "out.zip"
        dest = tmp_path / "extracted"

        app = create_app()
        result = runner.invoke(
            app,
            ["archive", "zip-cmd", str(src), "-o", str(archive)],
        )
        assert result.exit_code == 0
        assert archive.exists()

        result = runner.invoke(
            app,
            ["archive", "unzip", str(archive), "-d", str(dest)],
        )
        assert result.exit_code == 0
        assert dest.exists()
        assert list(dest.rglob("*.txt"))

    def test_zip_json(self, runner: CliRunner, tmp_path: Path) -> None:
        src = tmp_path / "data.txt"
        src.write_text("hello", encoding="utf-8")
        archive = tmp_path / "test.zip"

        app = create_app()
        result = runner.invoke(
            app,
            ["--json", "archive", "zip-cmd", str(src), "-o", str(archive)],
        )
        assert result.exit_code == 0
        data = json.loads(result.output)
        assert data["file_count"] == 1
        assert archive.exists()


class TestArchiveList:
    def test_list_zip(self, runner: CliRunner, tmp_path: Path) -> None:
        src = tmp_path / "file.txt"
        src.write_text("content", encoding="utf-8")
        archive = tmp_path / "listing.zip"

        app = create_app()
        runner.invoke(app, ["archive", "zip-cmd", str(src), "-o", str(archive)])

        result = runner.invoke(app, ["archive", "list", str(archive)])
        assert result.exit_code == 0
        assert "file.txt" in result.output

    def test_list_json(self, runner: CliRunner, tmp_path: Path) -> None:
        src = tmp_path / "file.txt"
        src.write_text("content", encoding="utf-8")
        archive = tmp_path / "listing.zip"

        app = create_app()
        runner.invoke(app, ["archive", "zip-cmd", str(src), "-o", str(archive)])

        result = runner.invoke(app, ["--json", "archive", "list", str(archive)])
        assert result.exit_code == 0
        data = json.loads(result.output)
        assert data["format"] == "zip"
        assert data["file_count"] == 1

    def test_list_nonexistent(self, runner: CliRunner, tmp_path: Path) -> None:
        app = create_app()
        result = runner.invoke(app, ["archive", "list", str(tmp_path / "nope.zip")])
        assert result.exit_code == 1
