"""Database service — SQLite inspection, read-only queries, and export."""

from __future__ import annotations

import csv
import json
import re
import sqlite3
from pathlib import Path
from typing import Any

from preonic.exceptions import CommandError, ValidationError

__all__ = [
    "DatabaseService",
]

# Keywords that are NOT allowed in a query (write/DDL operations).
_BLOCKED_KEYWORDS = re.compile(
    r"^\s*(INSERT|UPDATE|DELETE|DROP|ALTER|CREATE|REPLACE|ATTACH|DETACH|PRAGMA\s+write|VACUUM)\b",
    re.IGNORECASE | re.DOTALL,
)

# Allowed read-only prefixes.
_ALLOWED_PREFIXES = re.compile(
    r"^\s*(SELECT|WITH|EXPLAIN|PRAGMA)\b",
    re.IGNORECASE,
)


def _validate_read_only(query: str) -> None:
    """Reject any query that is not SELECT-only."""
    stripped = query.strip()
    if not stripped:
        raise ValidationError("Query must not be empty.")

    if _BLOCKED_KEYWORDS.search(stripped):
        raise ValidationError(
            "Write/DDL statements are not allowed. Only SELECT queries are supported."
        )

    if not _ALLOWED_PREFIXES.match(stripped):
        raise ValidationError("Only SELECT, WITH, EXPLAIN, and PRAGMA queries are allowed.")


class DatabaseService:
    """SQLite database inspection, read-only queries, and table export."""

    @staticmethod
    def sqlite_info(db_path: str) -> dict[str, Any]:
        """Return metadata about a SQLite database.

        Includes tables, views, size, page_count, page_size, encoding,
        and journal_mode.
        """
        path = Path(db_path)
        if not path.is_file():
            raise CommandError(f"Database file not found: {db_path}")

        try:
            conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
        except sqlite3.Error as exc:
            raise CommandError(f"Failed to open database: {exc}") from exc

        info: dict[str, Any] = {
            "path": str(path.resolve()),
            "size_bytes": path.stat().st_size,
        }

        try:
            cur = conn.cursor()

            cur.execute(
                "SELECT name, type FROM sqlite_master "
                "WHERE type IN ('table', 'view') AND name NOT LIKE 'sqlite_%' "
                "ORDER BY type, name"
            )
            objects = cur.fetchall()
            info["tables"] = [row[0] for row in objects if row[1] == "table"]
            info["views"] = [row[0] for row in objects if row[1] == "view"]
            info["table_count"] = len(info["tables"])
            info["view_count"] = len(info["views"])

            cur.execute("PRAGMA page_count")
            info["page_count"] = cur.fetchone()[0]

            cur.execute("PRAGMA page_size")
            info["page_size"] = cur.fetchone()[0]

            cur.execute("PRAGMA encoding")
            info["encoding"] = cur.fetchone()[0]

            cur.execute("PRAGMA journal_mode")
            info["journal_mode"] = cur.fetchone()[0]

        except sqlite3.Error as exc:
            raise CommandError(f"Failed to read database metadata: {exc}") from exc
        finally:
            conn.close()

        return info

    @staticmethod
    def sqlite_query(
        db_path: str,
        query: str,
        params: list[Any] | None = None,
    ) -> dict[str, Any]:
        """Execute a read-only query and return results.

        Only SELECT, WITH, EXPLAIN, and PRAGMA queries are allowed.
        """
        _validate_read_only(query)

        path = Path(db_path)
        if not path.is_file():
            raise CommandError(f"Database file not found: {db_path}")

        try:
            conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
        except sqlite3.Error as exc:
            raise CommandError(f"Failed to open database: {exc}") from exc

        try:
            conn.row_factory = sqlite3.Row
            cur = conn.cursor()

            bound_params: tuple[Any, ...] = ()
            if params is not None:
                bound_params = tuple(params)

            cur.execute(query, bound_params)
            rows = cur.fetchall()
            columns = [desc[0] for desc in cur.description] if cur.description else []

            result_rows = [list(row) for row in rows]

            return {
                "columns": columns,
                "rows": result_rows,
                "row_count": len(result_rows),
            }
        except sqlite3.Error as exc:
            raise CommandError(f"Query failed: {exc}") from exc
        finally:
            conn.close()

    @staticmethod
    def sqlite_export(
        db_path: str,
        table: str,
        output: str,
        fmt: str = "csv",
    ) -> dict[str, Any]:
        """Export a table to CSV or JSON."""
        if fmt not in ("csv", "json"):
            raise ValidationError(f"Unsupported format: {fmt}. Use 'csv' or 'json'.")

        path = Path(db_path)
        if not path.is_file():
            raise CommandError(f"Database file not found: {db_path}")

        try:
            conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
        except sqlite3.Error as exc:
            raise CommandError(f"Failed to open database: {exc}") from exc

        try:
            conn.row_factory = sqlite3.Row
            cur = conn.cursor()

            cur.execute(
                "SELECT name FROM sqlite_master WHERE type IN ('table', 'view') AND name = ?",
                (table,),
            )
            if cur.fetchone() is None:
                raise CommandError(f"Table or view not found: {table}")

            cur.execute(f'SELECT * FROM "{table}"')
            rows = cur.fetchall()
            columns = [desc[0] for desc in cur.description] if cur.description else []

            out_path = Path(output)
            out_path.parent.mkdir(parents=True, exist_ok=True)

            row_count = len(rows)

            if fmt == "csv":
                with open(out_path, "w", newline="", encoding="utf-8") as f:
                    writer = csv.writer(f)
                    writer.writerow(columns)
                    for row in rows:
                        writer.writerow(list(row))
            else:
                json_rows = [dict(zip(columns, list(row), strict=True)) for row in rows]
                out_path.write_text(
                    json.dumps(json_rows, indent=2, default=str) + "\n",
                    encoding="utf-8",
                )

            return {
                "table": table,
                "format": fmt,
                "output": str(out_path.resolve()),
                "row_count": row_count,
            }
        except sqlite3.Error as exc:
            raise CommandError(f"Export failed: {exc}") from exc
        finally:
            conn.close()
