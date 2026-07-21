"""Tests for the date command group."""

from __future__ import annotations

import datetime
import json
from typing import TYPE_CHECKING

from preonic.cli import create_app

if TYPE_CHECKING:
    from typer.testing import CliRunner


class TestDateToday:
    def test_today(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["date", "today"])
        assert result.exit_code == 0
        today = datetime.date.today().isoformat()
        assert today in result.output

    def test_json_mode(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["--json", "date", "today"])
        assert result.exit_code == 0
        data = json.loads(result.output)
        assert data["date"] == datetime.date.today().isoformat()
        assert "day_of_week" in data


class TestDateTomorrow:
    def test_tomorrow(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["date", "tomorrow"])
        assert result.exit_code == 0
        tomorrow = (datetime.date.today() + datetime.timedelta(days=1)).isoformat()
        assert tomorrow in result.output

    def test_json_mode(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["--json", "date", "tomorrow"])
        assert result.exit_code == 0
        data = json.loads(result.output)
        expected = (datetime.date.today() + datetime.timedelta(days=1)).isoformat()
        assert data["date"] == expected


class TestDateYesterday:
    def test_yesterday(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["date", "yesterday"])
        assert result.exit_code == 0
        yesterday = (datetime.date.today() - datetime.timedelta(days=1)).isoformat()
        assert yesterday in result.output

    def test_json_mode(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["--json", "date", "yesterday"])
        assert result.exit_code == 0
        data = json.loads(result.output)
        expected = (datetime.date.today() - datetime.timedelta(days=1)).isoformat()
        assert data["date"] == expected


class TestDateWeekday:
    def test_weekday(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["date", "weekday"])
        assert result.exit_code == 0

    def test_weekday_specific(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["date", "weekday", "--date", "2024-01-01"])
        assert result.exit_code == 0
        assert "Monday" in result.output

    def test_json_mode(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["--json", "date", "weekday"])
        assert result.exit_code == 0
        data = json.loads(result.output)
        assert "day_of_week" in data
        assert "is_weekend" in data
