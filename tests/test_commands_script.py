"""Tests for the script command group."""

from __future__ import annotations

import json
from typing import TYPE_CHECKING

from preonic.cli import create_app

if TYPE_CHECKING:
    from pathlib import Path

    from typer.testing import CliRunner


class TestScriptCommand:
    def test_help(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["script", "--help"])
        assert result.exit_code == 0

    def test_callback_no_subcommand(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["script"])
        assert result.exit_code == 0

    def test_create(self, runner: CliRunner, tmp_path: Path) -> None:
        script_file = tmp_path / "test.psc"
        app = create_app()
        result = runner.invoke(app, ["script", "create", str(script_file)])
        assert result.exit_code == 0
        assert script_file.exists()

    def test_create_json(self, runner: CliRunner, tmp_path: Path) -> None:
        script_file = tmp_path / "test.psc"
        app = create_app()
        result = runner.invoke(app, ["--json", "script", "create", str(script_file)])
        assert result.exit_code == 0
        data = json.loads(result.output)
        assert "created" in data

    def test_create_no_overwrite_fails(self, runner: CliRunner, tmp_path: Path) -> None:
        script_file = tmp_path / "test.psc"
        script_file.write_text("echo hello", encoding="utf-8")
        app = create_app()
        result = runner.invoke(app, ["script", "create", str(script_file)])
        assert result.exit_code == 1

    def test_create_overwrite(self, runner: CliRunner, tmp_path: Path) -> None:
        script_file = tmp_path / "test.psc"
        script_file.write_text("old content", encoding="utf-8")
        app = create_app()
        result = runner.invoke(app, ["script", "create", str(script_file), "--overwrite"])
        assert result.exit_code == 0

    def test_run_simple_script(self, runner: CliRunner, tmp_path: Path) -> None:
        script_file = tmp_path / "simple.psc"
        script_file.write_text(
            "# A comment\nabout\n",
            encoding="utf-8",
        )
        app = create_app()
        result = runner.invoke(app, ["script", "run", str(script_file)])
        assert result.exit_code == 0
        assert "passed" in result.output.lower() or "1" in result.output

    def test_run_json_output(self, runner: CliRunner, tmp_path: Path) -> None:
        script_file = tmp_path / "test.psc"
        script_file.write_text("about\n", encoding="utf-8")
        app = create_app()
        result = runner.invoke(app, ["script", "run", str(script_file), "-j"])
        assert result.exit_code == 0
        data = json.loads(result.output)
        assert "total" in data

    def test_run_nonexistent_fails(self, runner: CliRunner, tmp_path: Path) -> None:
        app = create_app()
        result = runner.invoke(app, ["script", "run", str(tmp_path / "nope.psc")])
        assert result.exit_code == 1

    def test_run_with_variables(self, runner: CliRunner, tmp_path: Path) -> None:
        script_file = tmp_path / "vars.psc"
        script_file.write_text(
            "MY_CMD=about\n$MY_CMD\n",
            encoding="utf-8",
        )
        app = create_app()
        result = runner.invoke(app, ["script", "run", str(script_file)])
        assert result.exit_code == 0

    def test_run_empty_script(self, runner: CliRunner, tmp_path: Path) -> None:
        script_file = tmp_path / "empty.psc"
        script_file.write_text("", encoding="utf-8")
        app = create_app()
        result = runner.invoke(app, ["script", "run", str(script_file)])
        assert result.exit_code == 0
