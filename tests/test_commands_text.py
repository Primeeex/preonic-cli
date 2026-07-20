from __future__ import annotations

from typing import TYPE_CHECKING

from preonic.cli import create_app

if TYPE_CHECKING:
    from typer.testing import CliRunner


class TestTextCount:
    def test_help(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["text", "--help"])
        assert result.exit_code == 0

    def test_count_stdin(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["text", "count"], input="hello world")
        assert result.exit_code == 0
        assert "Characters" in result.output or "characters" in result.output.lower()


class TestTextSort:
    def test_sort(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["text", "sort"], input="c\nb\na\n")
        assert result.exit_code == 0

    def test_help(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["text", "sort", "--help"])
        assert result.exit_code == 0


class TestTextUnique:
    def test_unique(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["text", "unique"], input="a\nb\na\nc\n")
        assert result.exit_code == 0


class TestTextClean:
    def test_clean(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["text", "clean"], input="  hello    world  ")
        assert result.exit_code == 0


class TestTextCase:
    def test_lower(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["text", "lower"], input="HELLO")
        assert result.exit_code == 0

    def test_upper(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["text", "upper"], input="hello")
        assert result.exit_code == 0

    def test_title(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["text", "title"], input="hello world")
        assert result.exit_code == 0

    def test_camel(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["text", "camel", "hello world"])
        assert result.exit_code == 0

    def test_snake(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["text", "snake", "helloWorld"])
        assert result.exit_code == 0

    def test_kebab(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["text", "kebab", "helloWorld"])
        assert result.exit_code == 0


class TestTextReverse:
    def test_reverse(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["text", "reverse"], input="hello")
        assert result.exit_code == 0


class TestTextTrim:
    def test_trim(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["text", "trim"], input="  hello  ")
        assert result.exit_code == 0


class TestTextDedupe:
    def test_dedupe(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["text", "dedupe"], input="a\na\nb\n")
        assert result.exit_code == 0
