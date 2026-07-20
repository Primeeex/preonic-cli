"""Tests for formatting utilities."""

from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path

from preonic.utils.formatting import (
    format_bytes,
    format_duration,
    format_number,
    format_path_relative,
    format_table_name,
    format_timestamp,
    pluralize,
)


class TestFormatBytes:
    def test_zero(self) -> None:
        assert format_bytes(0) == "0 B"

    def test_kibibytes(self) -> None:
        assert format_bytes(1024) == "1 KiB"
        assert "KiB" in format_bytes(1536)

    def test_mebibytes(self) -> None:
        assert "MiB" in format_bytes(1048576)

    def test_negative(self) -> None:
        assert format_bytes(-1024) == "-1 KiB"


class TestFormatDuration:
    def test_milliseconds(self) -> None:
        assert "ms" in format_duration(0.05)

    def test_seconds(self) -> None:
        assert "s" in format_duration(30.0)

    def test_minutes(self) -> None:
        result = format_duration(120)
        assert "m" in result
        assert "s" in result

    def test_hours(self) -> None:
        result = format_duration(3700)
        assert "h" in result


class TestFormatNumber:
    def test_thousands(self) -> None:
        assert format_number(1234567) == "1,234,567"

    def test_small(self) -> None:
        assert format_number(42) == "42"


class TestFormatPathRelative:
    def test_relative(self) -> None:
        r = format_path_relative(Path("/a/b/c"), Path("/a"))
        assert r == "b/c"

    def test_not_relative(self) -> None:
        r = format_path_relative(Path("/x/y"), Path("/a"))
        assert r == "/x/y"


class TestFormatTableName:
    def test_snake_case(self) -> None:
        assert format_table_name("hello_world") == "Hello World"


class TestFormatTimestamp:
    def test_custom_format(self) -> None:
        dt = datetime(2024, 1, 15, 10, 30, 0, tzinfo=UTC)
        r = format_timestamp(dt, fmt="%Y-%m-%d")
        assert r == "2024-01-15"

    def test_default(self) -> None:
        r = format_timestamp()
        assert len(r) > 0


class TestPluralize:
    def test_singular(self) -> None:
        assert pluralize(1, "file") == "file"

    def test_plural(self) -> None:
        assert pluralize(2, "file") == "files"

    def test_custom_plural(self) -> None:
        assert pluralize(0, "child", "children") == "children"
