from __future__ import annotations

from typing import TYPE_CHECKING

from preonic.cli import create_app

if TYPE_CHECKING:
    from typer.testing import CliRunner


class TestPasswordGenerate:
    def test_help(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["password", "--help"])
        assert result.exit_code == 0

    def test_generate_default(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["password", "generate"])
        assert result.exit_code == 0

    def test_generate_custom_length(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["password", "generate", "--length", "30"])
        assert result.exit_code == 0

    def test_generate_multiple(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["password", "generate", "--count", "3"])
        assert result.exit_code == 0

    def test_generate_pronounceable(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["password", "generate", "--pronounceable"])
        assert result.exit_code == 0

    def test_generate_diceware(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["password", "generate", "--diceware"])
        assert result.exit_code == 0

    def test_json_mode(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["--json", "password", "generate", "--count", "2"])
        assert result.exit_code == 0
        assert '"passwords"' in result.output


class TestPasswordStrength:
    def test_strength(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["password", "strength", "MyP@ssw0rd!"])
        assert result.exit_code == 0
        assert "Score" in result.output or "score" in result.output.lower()

    def test_strength_json(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["--json", "password", "strength", "test"])
        assert result.exit_code == 0
        assert '"score"' in result.output

    def test_strength_help(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["password", "strength", "--help"])
        assert result.exit_code == 0


class TestPasswordEntropy:
    def test_entropy(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["password", "entropy", "hello123"])
        assert result.exit_code == 0
        assert "Entropy" in result.output or "entropy" in result.output.lower()

    def test_entropy_json(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["--json", "password", "entropy", "test"])
        assert result.exit_code == 0
        assert '"entropy"' in result.output


class TestPasswordCheck:
    def test_check_valid(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["password", "check", "MyStr0ng!P@ss"])
        assert result.exit_code == 0

    def test_check_weak(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["password", "check", "weak"])
        assert "Password check failed" in result.output

    def test_check_help(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["password", "check", "--help"])
        assert result.exit_code == 0
