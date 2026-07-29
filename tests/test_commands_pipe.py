"""Tests for the pipe command group."""

from __future__ import annotations

from typing import TYPE_CHECKING

from preonic.cli import create_app

if TYPE_CHECKING:
    from typer.testing import CliRunner


class TestPipeCommand:
    def test_help(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["pipe", "--help"])
        assert result.exit_code == 0

    def test_callback_no_subcommand(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["pipe"])
        assert result.exit_code == 0

    def test_jq_extract(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["pipe", "jq", ".name"], input='{"name": "test", "age": 5}')
        assert result.exit_code == 0
        assert "test" in result.output

    def test_jq_nested(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(
            app, ["pipe", "jq", ".user.name"], input='{"user": {"name": "alice"}}'
        )
        assert result.exit_code == 0
        assert "alice" in result.output

    def test_jq_array_index(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["pipe", "jq", ".items[0]"], input='{"items": ["a", "b", "c"]}')
        assert result.exit_code == 0
        assert "a" in result.output

    def test_transform_count(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(
            app,
            ["pipe", "transform", "--count"],
            input="[1, 2, 3, 4, 5]",
        )
        assert result.exit_code == 0
        assert "5" in result.output

    def test_transform_sort(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(
            app,
            ["pipe", "transform", "--sort", "name"],
            input='[{"name": "z"}, {"name": "a"}, {"name": "m"}]',
        )
        assert result.exit_code == 0
        assert '"a"' in result.output

    def test_transform_unique(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(
            app,
            ["pipe", "transform", "--unique", "name"],
            input='[{"name": "a"}, {"name": "b"}, {"name": "a"}]',
        )
        assert result.exit_code == 0

    def test_transform_limit(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(
            app,
            ["pipe", "transform", "--limit", "2"],
            input="[1, 2, 3, 4, 5]",
        )
        assert result.exit_code == 0

    def test_transform_flatten(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(
            app,
            ["pipe", "transform", "--flatten"],
            input="[[1, 2], [3, 4]]",
        )
        assert result.exit_code == 0

    def test_transform_field(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(
            app,
            ["pipe", "transform", "--field", "items"],
            input='{"items": [1, 2], "other": "x"}',
        )
        assert result.exit_code == 0
