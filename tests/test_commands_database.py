"""Tests for the database command group."""

from __future__ import annotations

import json
import sqlite3
from typing import TYPE_CHECKING

from preonic.cli import create_app

if TYPE_CHECKING:
    from pathlib import Path

    from typer.testing import CliRunner


def _create_test_db(path: Path) -> None:
    conn = sqlite3.connect(str(path))
    conn.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT, age INTEGER)")
    conn.execute("INSERT INTO users VALUES (1, 'Alice', 30)")
    conn.execute("INSERT INTO users VALUES (2, 'Bob', 25)")
    conn.execute("CREATE TABLE posts (id INTEGER PRIMARY KEY, title TEXT, user_id INTEGER)")
    conn.execute("INSERT INTO posts VALUES (1, 'Hello', 1)")
    conn.execute("INSERT INTO posts VALUES (2, 'World', 2)")
    conn.execute("CREATE VIEW active_users AS SELECT * FROM users WHERE age >= 25")
    conn.commit()
    conn.close()


class TestDatabaseCommand:
    def test_help(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["database", "--help"])
        assert result.exit_code == 0

    def test_callback_no_subcommand(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["database"])
        assert result.exit_code == 0

    def test_sqlite_info(self, runner: CliRunner, tmp_path: Path) -> None:
        db_path = tmp_path / "test.db"
        _create_test_db(db_path)
        app = create_app()
        result = runner.invoke(app, ["database", "sqlite-info", str(db_path)])
        assert result.exit_code == 0

    def test_sqlite_info_json(self, runner: CliRunner, tmp_path: Path) -> None:
        db_path = tmp_path / "test.db"
        _create_test_db(db_path)
        app = create_app()
        result = runner.invoke(app, ["--json", "database", "sqlite-info", str(db_path)])
        assert result.exit_code == 0
        data = json.loads(result.output)
        assert "tables" in data

    def test_sqlite_query_select(self, runner: CliRunner, tmp_path: Path) -> None:
        db_path = tmp_path / "test.db"
        _create_test_db(db_path)
        app = create_app()
        result = runner.invoke(
            app, ["database", "sqlite-query", str(db_path), "SELECT * FROM users"]
        )
        assert result.exit_code == 0

    def test_sqlite_query_json(self, runner: CliRunner, tmp_path: Path) -> None:
        db_path = tmp_path / "test.db"
        _create_test_db(db_path)
        app = create_app()
        result = runner.invoke(
            app,
            ["--json", "database", "sqlite-query", str(db_path), "SELECT * FROM users"],
        )
        assert result.exit_code == 0
        data = json.loads(result.output)
        assert "columns" in data
        assert "rows" in data

    def test_sqlite_query_non_select_fails(self, runner: CliRunner, tmp_path: Path) -> None:
        db_path = tmp_path / "test.db"
        _create_test_db(db_path)
        app = create_app()
        result = runner.invoke(
            app,
            ["database", "sqlite-query", str(db_path), "DROP TABLE users"],
        )
        assert result.exit_code == 1

    def test_sqlite_export_csv(self, runner: CliRunner, tmp_path: Path) -> None:
        db_path = tmp_path / "test.db"
        _create_test_db(db_path)
        output = tmp_path / "export.csv"
        app = create_app()
        result = runner.invoke(
            app,
            ["database", "sqlite-export", str(db_path), "users", "-o", str(output)],
        )
        assert result.exit_code == 0
        assert output.exists()

    def test_sqlite_export_json(self, runner: CliRunner, tmp_path: Path) -> None:
        db_path = tmp_path / "test.db"
        _create_test_db(db_path)
        output = tmp_path / "export.json"
        app = create_app()
        result = runner.invoke(
            app,
            [
                "database",
                "sqlite-export",
                str(db_path),
                "users",
                "-o",
                str(output),
                "-f",
                "json",
            ],
        )
        assert result.exit_code == 0
        assert output.exists()

    def test_sqlite_nonexistent_fails(self, runner: CliRunner, tmp_path: Path) -> None:
        app = create_app()
        result = runner.invoke(app, ["database", "sqlite-info", str(tmp_path / "nope.db")])
        assert result.exit_code == 1
