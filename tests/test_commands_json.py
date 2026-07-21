from __future__ import annotations

from typing import TYPE_CHECKING

from preonic.cli import create_app

if TYPE_CHECKING:
    from typer.testing import CliRunner


SAMPLE_JSON = '{"name": "test", "value": 42}'
SAMPLE_INVALID = "{invalid json}"


class TestJsonFormat:
    def test_help(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["json", "--help"])
        assert result.exit_code == 0

    def test_format_stdin(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["json", "format"], input=SAMPLE_JSON)
        assert result.exit_code == 0

    def test_format_invalid(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["json", "format"], input=SAMPLE_INVALID)
        assert result.exit_code != 0


class TestJsonValidate:
    def test_valid(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["json", "validate"], input=SAMPLE_JSON)
        assert result.exit_code == 0

    def test_invalid(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["json", "validate"], input=SAMPLE_INVALID)
        assert result.exit_code != 0

    def test_help(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["json", "validate", "--help"])
        assert result.exit_code == 0


class TestJsonMinify:
    def test_minify(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["json", "minify"], input=SAMPLE_JSON)
        assert result.exit_code == 0


class TestJsonSort:
    def test_sort(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["json", "sort"], input='{"b": 1, "a": 2}')
        assert result.exit_code == 0

    def test_sort_help(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["json", "sort", "--help"])
        assert result.exit_code == 0


class TestJsonDiff:
    def test_diff_identical(self, runner: CliRunner, tmp_path: str) -> None:
        app = create_app()
        a = tmp_path / "a.json"
        b = tmp_path / "b.json"
        a.write_text('{"a": 1}')
        b.write_text('{"a": 1}')
        result = runner.invoke(app, ["json", "diff", str(a), str(b)])
        assert result.exit_code == 0

    def test_diff_different(self, runner: CliRunner, tmp_path: str) -> None:
        app = create_app()
        a = tmp_path / "a.json"
        b = tmp_path / "b.json"
        a.write_text('{"a": 1}')
        b.write_text('{"a": 2}')
        result = runner.invoke(app, ["json", "diff", str(a), str(b)])
        assert result.exit_code == 0
        assert "changed" in result.output.lower() or "Changed" in result.output


class TestJsonQuery:
    def test_query(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["json", "query", "name"], input='{"name": "test"}')
        assert result.exit_code == 0
        assert "test" in result.output

    def test_query_nested(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["json", "query", "a.b"], input='{"a": {"b": 42}}')
        assert result.exit_code == 0
        assert "42" in result.output


class TestJsonMerge:
    def test_merge_two_dicts(self, runner: CliRunner, tmp_path: str) -> None:
        a = tmp_path / "a.json"
        b = tmp_path / "b.json"
        a.write_text('{"a": 1}')
        b.write_text('{"b": 2}')
        app = create_app()
        result = runner.invoke(app, ["json", "merge", str(a), str(b)])
        assert result.exit_code == 0
        assert '"a"' in result.output
        assert '"b"' in result.output

    def test_merge_with_overwrite(self, runner: CliRunner, tmp_path: str) -> None:
        a = tmp_path / "a.json"
        b = tmp_path / "b.json"
        a.write_text('{"a": 1}')
        b.write_text('{"a": 2, "b": 3}')
        app = create_app()
        result = runner.invoke(app, ["json", "merge", str(a), str(b)])
        assert result.exit_code == 0
        assert '"a"' in result.output
        assert '"b"' in result.output

    def test_merge_nested(self, runner: CliRunner, tmp_path: str) -> None:
        a = tmp_path / "a.json"
        b = tmp_path / "b.json"
        a.write_text('{"nested": {"a": 1}}')
        b.write_text('{"nested": {"b": 2}}')
        app = create_app()
        result = runner.invoke(app, ["json", "merge", str(a), str(b)])
        assert result.exit_code == 0

    def test_merge_invalid_file(self, runner: CliRunner, tmp_path: str) -> None:
        a = tmp_path / "a.json"
        a.write_text("invalid json")
        app = create_app()
        result = runner.invoke(app, ["json", "merge", str(a)])
        assert result.exit_code != 0

    def test_merge_output_file(self, runner: CliRunner, tmp_path: str) -> None:
        a = tmp_path / "a.json"
        b = tmp_path / "b.json"
        out = tmp_path / "out.json"
        a.write_text('{"a": 1}')
        b.write_text('{"b": 2}')
        app = create_app()
        result = runner.invoke(app, ["json", "merge", str(a), str(b), "--output", str(out)])
        assert result.exit_code == 0
        assert out.is_file()
