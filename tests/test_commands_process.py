"""Tests for the process command group."""

from __future__ import annotations

import json
from typing import TYPE_CHECKING

import pytest

from preonic.cli import create_app

if TYPE_CHECKING:
    from typer.testing import CliRunner


def _psutil_available() -> bool:
    try:
        import psutil  # noqa: F401

        return True
    except ImportError:
        return False


class TestProcessCommand:
    def test_help(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["process", "--help"])
        assert result.exit_code == 0

    def test_callback_no_subcommand(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["process"])
        assert result.exit_code == 0


@pytest.mark.skipif(not _psutil_available(), reason="psutil not installed")
class TestProcessCommandWithPsutil:
    def test_list(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["process", "list"])
        assert result.exit_code == 0

    def test_list_json(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["--json", "process", "list"])
        assert result.exit_code == 0

    def test_list_sort_memory(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["process", "list", "--sort", "memory"])
        assert result.exit_code == 0

    def test_list_top(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["process", "list", "-n", "5"])
        assert result.exit_code == 0

    def test_info_current(self, runner: CliRunner) -> None:
        import os

        app = create_app()
        result = runner.invoke(app, ["process", "info", str(os.getpid())])
        assert result.exit_code == 0

    def test_info_json(self, runner: CliRunner) -> None:
        import os

        app = create_app()
        result = runner.invoke(app, ["--json", "process", "info", str(os.getpid())])
        assert result.exit_code == 0
        data = json.loads(result.output)
        assert "pid" in data

    def test_search(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["process", "search", "python"])
        assert result.exit_code == 0

    def test_search_json(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["--json", "process", "search", "python"])
        assert result.exit_code == 0

    def test_tree(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["process", "tree"])
        assert result.exit_code == 0
