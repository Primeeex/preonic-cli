"""Tests for env commands including the new diff subcommand."""

from __future__ import annotations

import json
from typing import TYPE_CHECKING

from preonic.cli import create_app

if TYPE_CHECKING:
    from pathlib import Path

    from typer.testing import CliRunner


class TestEnvDiff:
    def test_help(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["env", "diff", "--help"])
        assert result.exit_code == 0

    def test_save_snapshot(self, runner: CliRunner, tmp_path: Path) -> None:
        snap = tmp_path / "snapshot.json"
        app = create_app()
        result = runner.invoke(app, ["env", "diff", "--save", str(snap)])
        assert result.exit_code == 0
        assert snap.is_file()

    def test_compare_snapshot(self, runner: CliRunner, tmp_path: Path) -> None:
        snap = tmp_path / "snapshot.json"
        snap.write_text(json.dumps({"TEST_VAR": "old_value"}), encoding="utf-8")
        import os

        os.environ["TEST_VAR"] = "new_value"
        app = create_app()
        result = runner.invoke(app, ["env", "diff", "--snapshot", str(snap)])
        assert result.exit_code == 0

    def test_save_snapshot_json(self, runner: CliRunner, tmp_path: Path) -> None:
        snap = tmp_path / "snapshot.json"
        app = create_app()
        result = runner.invoke(app, ["--json", "env", "diff", "--save", str(snap)])
        assert result.exit_code == 0
        assert "saved" in result.output.lower()

    def test_no_args_fails(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["env", "diff"])
        assert result.exit_code != 0

    def test_nonexistent_snapshot(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["env", "diff", "--snapshot", "/nonexistent/snap.json"])
        assert result.exit_code != 0
