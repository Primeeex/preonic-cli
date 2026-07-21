"""Tests for the path command group."""

from __future__ import annotations

import json
from typing import TYPE_CHECKING

from preonic.cli import create_app

if TYPE_CHECKING:
    from pathlib import Path

    from typer.testing import CliRunner


class TestPathNormalize:
    def test_normalize(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["path", "normalize", "/foo//bar/../baz"])
        assert result.exit_code == 0
        assert "baz" in result.output

    def test_normalize_help(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["path", "normalize", "--help"])
        assert result.exit_code == 0


class TestPathResolve:
    def test_resolve(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["path", "resolve", "."])
        assert result.exit_code == 0

    def test_resolve_relative(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["path", "resolve", "tests"])
        assert result.exit_code == 0
        assert "tests" in result.output


class TestPathExists:
    def test_exists_true(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["path", "exists", "."])
        assert result.exit_code == 0
        assert "exists" in result.output.lower()

    def test_exists_false(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["path", "exists", "/nonexistent/path/xyz"])
        assert result.exit_code == 1


class TestPathJoin:
    def test_join(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["path", "join", "foo", "bar", "baz"])
        assert result.exit_code == 0
        assert "foo" in result.output
        assert "bar" in result.output
        assert "baz" in result.output

    def test_json_mode(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["--json", "path", "join", "foo", "bar"])
        assert result.exit_code == 0
        data = json.loads(result.output)
        assert "bar" in data["joined"]


class TestPathSplit:
    def test_split(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["path", "split", "/foo/bar.txt"])
        assert result.exit_code == 0
        assert "bar.txt" in result.output

    def test_json_mode(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["--json", "path", "split", "/foo/bar.txt"])
        assert result.exit_code == 0
        data = json.loads(result.output)
        assert data["name"] == "bar.txt"
        assert data["stem"] == "bar"
        assert data["suffix"] == ".txt"


class TestPathInfo:
    def test_info(self, runner: CliRunner, tmp_path: Path) -> None:
        p = tmp_path / "info_test.txt"
        p.write_text("hello", encoding="utf-8")
        app = create_app()
        result = runner.invoke(app, ["path", "info", str(p)])
        assert result.exit_code == 0
        assert "file" in result.output.lower() or "info" in result.output.lower()

    def test_json_mode(self, runner: CliRunner, tmp_path: Path) -> None:
        p = tmp_path / "info_test.txt"
        p.write_text("hello", encoding="utf-8")
        app = create_app()
        result = runner.invoke(app, ["--json", "path", "info", str(p)])
        assert result.exit_code == 0
        data = json.loads(result.output)
        assert data["type"] == "file"
        assert data["exists"] is True
