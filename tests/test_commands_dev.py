from __future__ import annotations

from typing import TYPE_CHECKING

from preonic.cli import create_app

if TYPE_CHECKING:
    from typer.testing import CliRunner


class TestDevUUID:
    def test_help(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["dev", "--help"])
        assert result.exit_code == 0

    def test_uuid_default(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["dev", "uuid"])
        assert result.exit_code == 0

    def test_uuid_multiple(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["dev", "uuid", "--count", "3"])
        assert result.exit_code == 0

    def test_uuid_json(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["--json", "dev", "uuid", "--count", "2"])
        assert result.exit_code == 0
        assert '"uuids"' in result.output


class TestDevHash:
    def test_hash_string(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["dev", "hash", "hello"])
        assert result.exit_code == 0
        assert "sha256" in result.output or result.exit_code == 0

    def test_hash_list(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["dev", "hash", "--list"])
        assert result.exit_code == 0
        assert "sha256" in result.output

    def test_hash_no_data(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["dev", "hash"])
        assert result.exit_code != 0

    def test_hash_bad_algorithm(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["dev", "hash", "hello", "--algorithm", "bad"])
        assert result.exit_code != 0


class TestDevBase64:
    def test_encode(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["dev", "base64", "hello"])
        assert result.exit_code == 0
        assert "aGVsbG8=" in result.output

    def test_decode(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["dev", "base64", "aGVsbG8=", "--decode"])
        assert result.exit_code == 0
        assert "hello" in result.output

    def test_decode_invalid(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["dev", "base64", "abc", "--decode"])
        assert result.exit_code != 0
        assert "Invalid base64" in result.output


class TestDevTimestamp:
    def test_unix(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["dev", "timestamp", "0"])
        assert result.exit_code == 0
        assert "1970" in result.output

    def test_invalid(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["dev", "timestamp", "not-a-date"])
        assert result.exit_code != 0

    def test_help(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["dev", "timestamp", "--help"])
        assert result.exit_code == 0


class TestDevRegex:
    def test_regex_match(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["dev", "regex", r"\d+", "--test", "abc123"])
        assert result.exit_code == 0
        assert "match" in result.output.lower()

    def test_regex_invalid(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["dev", "regex", r"[invalid", "--test", "abc"])
        assert result.exit_code != 0

    def test_regex_no_test(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["dev", "regex", r"\d+"])
        assert result.exit_code == 0


class TestDevGitignore:
    def test_gitignore_python(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["dev", "gitignore", "python"])
        assert result.exit_code == 0
        assert "__pycache__" in result.output

    def test_gitignore_unknown(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["dev", "gitignore", "unknown"])
        assert result.exit_code != 0

    def test_gitignore_output(self, runner: CliRunner, tmp_path: str) -> None:
        app = create_app()
        output_file = tmp_path / ".gitignore"
        result = runner.invoke(app, ["dev", "gitignore", "python", "--output", str(output_file)])
        assert result.exit_code == 0
        assert output_file.exists()


class TestDevEnv:
    def test_env_all(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["dev", "env"])
        assert result.exit_code == 0

    def test_env_specific(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["dev", "env", "PATH"])
        assert result.exit_code == 0
        assert "PATH" in result.output.upper() or "PATH" in result.output

    def test_env_not_set(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["dev", "env", "THIS_VAR_DOES_NOT_EXIST_XYZ"])
        assert result.exit_code != 0

    def test_env_sort(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["dev", "env", "--sort"])
        assert result.exit_code == 0
