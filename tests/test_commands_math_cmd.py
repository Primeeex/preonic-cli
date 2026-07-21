"""Tests for the math command group."""

from __future__ import annotations

import json
from typing import TYPE_CHECKING

from preonic.cli import create_app

if TYPE_CHECKING:
    from typer.testing import CliRunner


class TestMathCalc:
    def test_calc_basic(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["math", "calc", "2 + 3"])
        assert result.exit_code == 0
        assert "5" in result.output

    def test_calc_function(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["math", "calc", "sqrt(16)"])
        assert result.exit_code == 0
        assert "4.0" in result.output

    def test_calc_invalid(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["math", "calc", "DROP TABLE"])
        assert result.exit_code == 1

    def test_calc_empty(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["math", "calc", ""])
        assert result.exit_code == 1

    def test_calc_help(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["math", "calc", "--help"])
        assert result.exit_code == 0

    def test_json_mode(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["--json", "math", "calc", "2 + 3"])
        assert result.exit_code == 0
        data = json.loads(result.output)
        assert data["result"] == 5.0
        assert data["expression"] == "2 + 3"


class TestMathPrime:
    def test_prime(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["math", "prime", "7"])
        assert result.exit_code == 0
        assert "is prime" in result.output

    def test_not_prime(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["math", "prime", "4"])
        assert result.exit_code == 0
        assert "not" in result.output.lower()

    def test_prime_list(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["math", "prime", "10", "--list"])
        assert result.exit_code == 0
        assert "2" in result.output

    def test_json_mode(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["--json", "math", "prime", "7"])
        assert result.exit_code == 0
        data = json.loads(result.output)
        assert data["is_prime"] is True
        assert data["number"] == 7


class TestMathFactorial:
    def test_factorial(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["math", "factorial", "5"])
        assert result.exit_code == 0
        assert "120" in result.output

    def test_factorial_zero(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["math", "factorial", "0"])
        assert result.exit_code == 0
        assert "1" in result.output

    def test_json_mode(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["--json", "math", "factorial", "5"])
        assert result.exit_code == 0
        data = json.loads(result.output)
        assert data["result"] == 120


class TestMathGcd:
    def test_gcd(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["math", "gcd", "12", "8"])
        assert result.exit_code == 0
        assert "4" in result.output

    def test_json_mode(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["--json", "math", "gcd", "12", "8"])
        assert result.exit_code == 0
        data = json.loads(result.output)
        assert data["result"] == 4


class TestMathFibonacci:
    def test_fibonacci(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["math", "fibonacci", "5"])
        assert result.exit_code == 0
        assert "0" in result.output
        assert "1" in result.output

    def test_json_mode(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["--json", "math", "fibonacci", "5"])
        assert result.exit_code == 0
        data = json.loads(result.output)
        assert data["sequence"] == [0, 1, 1, 2, 3]


class TestMathPercentage:
    def test_percentage(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["math", "percentage", "25", "200"])
        assert result.exit_code == 0
        assert "12.5" in result.output

    def test_json_mode(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["--json", "math", "percentage", "25", "200"])
        assert result.exit_code == 0
        data = json.loads(result.output)
        assert data["percentage"] == 12.5
