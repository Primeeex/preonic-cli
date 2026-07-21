"""Tests for the file command group."""

from __future__ import annotations

import hashlib
import json
from typing import TYPE_CHECKING

from preonic.cli import create_app

if TYPE_CHECKING:
    from pathlib import Path

    from typer.testing import CliRunner


class TestFileTouch:
    def test_touch(self, runner: CliRunner, tmp_path: Path) -> None:
        target = tmp_path / "touched.txt"
        app = create_app()
        result = runner.invoke(app, ["file", "touch", str(target)])
        assert result.exit_code == 0
        assert target.exists()

    def test_touch_creates_parent_dirs(self, runner: CliRunner, tmp_path: Path) -> None:
        target = tmp_path / "sub" / "deep" / "file.txt"
        app = create_app()
        result = runner.invoke(app, ["file", "touch", str(target)])
        assert result.exit_code == 0
        assert target.exists()

    def test_json_mode(self, runner: CliRunner, tmp_path: Path) -> None:
        target = tmp_path / "jtouch.txt"
        app = create_app()
        result = runner.invoke(app, ["--json", "file", "touch", str(target)])
        assert result.exit_code == 0
        data = json.loads(result.output)
        assert data["action"] in ("created", "updated")


class TestFileSize:
    def test_size(self, runner: CliRunner, tmp_path: Path) -> None:
        p = tmp_path / "sized.txt"
        p.write_text("hello world", encoding="utf-8")
        app = create_app()
        result = runner.invoke(app, ["file", "size", str(p)])
        assert result.exit_code == 0
        assert "11" in result.output or "11 B" in result.output

    def test_size_nonexistent(self, runner: CliRunner, tmp_path: Path) -> None:
        app = create_app()
        result = runner.invoke(app, ["file", "size", str(tmp_path / "nope.txt")])
        assert result.exit_code == 1

    def test_json_mode(self, runner: CliRunner, tmp_path: Path) -> None:
        p = tmp_path / "sized.txt"
        p.write_text("abc", encoding="utf-8")
        app = create_app()
        result = runner.invoke(app, ["--json", "file", "size", str(p)])
        assert result.exit_code == 0
        data = json.loads(result.output)
        assert data["size_bytes"] == 3


class TestFileChecksum:
    def test_checksum(self, runner: CliRunner, tmp_path: Path) -> None:
        p = tmp_path / "hashme.txt"
        content = "test data"
        p.write_text(content, encoding="utf-8")
        expected = hashlib.sha256(content.encode()).hexdigest()
        app = create_app()
        result = runner.invoke(app, ["file", "checksum", str(p)])
        assert result.exit_code == 0
        assert expected[:32] in result.output

    def test_checksum_md5(self, runner: CliRunner, tmp_path: Path) -> None:
        p = tmp_path / "hashme.txt"
        p.write_text("test", encoding="utf-8")
        app = create_app()
        result = runner.invoke(app, ["file", "checksum", str(p), "-a", "md5"])
        assert result.exit_code == 0

    def test_json_mode(self, runner: CliRunner, tmp_path: Path) -> None:
        p = tmp_path / "hashme.txt"
        p.write_text("data", encoding="utf-8")
        app = create_app()
        result = runner.invoke(app, ["--json", "file", "checksum", str(p)])
        assert result.exit_code == 0
        data = json.loads(result.output)
        assert "hash" in data
        assert data["algorithm"] == "sha256"


class TestFileHeadTail:
    def test_head(self, runner: CliRunner, tmp_path: Path) -> None:
        p = tmp_path / "lines.txt"
        p.write_text("line1\nline2\nline3\nline4\nline5\n", encoding="utf-8")
        app = create_app()
        result = runner.invoke(app, ["file", "head", str(p), "-n", "2"])
        assert result.exit_code == 0
        assert "line1" in result.output
        assert "line2" in result.output

    def test_tail(self, runner: CliRunner, tmp_path: Path) -> None:
        p = tmp_path / "lines.txt"
        p.write_text("line1\nline2\nline3\nline4\nline5\n", encoding="utf-8")
        app = create_app()
        result = runner.invoke(app, ["file", "tail", str(p), "-n", "2"])
        assert result.exit_code == 0
        assert "line4" in result.output
        assert "line5" in result.output

    def test_head_json(self, runner: CliRunner, tmp_path: Path) -> None:
        p = tmp_path / "lines.txt"
        p.write_text("a\nb\nc\n", encoding="utf-8")
        app = create_app()
        result = runner.invoke(app, ["--json", "file", "head", str(p), "-n", "1"])
        assert result.exit_code == 0
        data = json.loads(result.output)
        assert data["lines_returned"] == 1

    def test_tail_json(self, runner: CliRunner, tmp_path: Path) -> None:
        p = tmp_path / "lines.txt"
        p.write_text("a\nb\nc\n", encoding="utf-8")
        app = create_app()
        result = runner.invoke(app, ["--json", "file", "tail", str(p), "-n", "1"])
        assert result.exit_code == 0
        data = json.loads(result.output)
        assert data["lines_returned"] == 1
        assert data["total_lines"] == 3


class TestFileCopyMoveDelete:
    def test_copy(self, runner: CliRunner, tmp_path: Path) -> None:
        src = tmp_path / "src.txt"
        src.write_text("content", encoding="utf-8")
        dst = tmp_path / "dst.txt"
        app = create_app()
        result = runner.invoke(app, ["file", "copy", str(src), str(dst)])
        assert result.exit_code == 0
        assert dst.exists()
        assert dst.read_text(encoding="utf-8") == "content"

    def test_move(self, runner: CliRunner, tmp_path: Path) -> None:
        src = tmp_path / "src.txt"
        src.write_text("content", encoding="utf-8")
        dst = tmp_path / "dst.txt"
        app = create_app()
        result = runner.invoke(app, ["file", "move", str(src), str(dst)])
        assert result.exit_code == 0
        assert dst.exists()
        assert not src.exists()

    def test_delete(self, runner: CliRunner, tmp_path: Path) -> None:
        p = tmp_path / "to_delete.txt"
        p.write_text("bye", encoding="utf-8")
        app = create_app()
        result = runner.invoke(app, ["file", "delete", str(p)])
        assert result.exit_code == 0
        assert not p.exists()

    def test_copy_json(self, runner: CliRunner, tmp_path: Path) -> None:
        src = tmp_path / "src.txt"
        src.write_text("data", encoding="utf-8")
        dst = tmp_path / "dst.txt"
        app = create_app()
        result = runner.invoke(app, ["--json", "file", "copy", str(src), str(dst)])
        assert result.exit_code == 0
        data = json.loads(result.output)
        assert "destination" in data
