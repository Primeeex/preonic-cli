from __future__ import annotations

import json

import pytest

from preonic.services.json_service import JsonService


class TestJsonServiceParse:
    def test_parse_object(self) -> None:
        result = JsonService.parse('{"a": 1}')
        assert result == {"a": 1}

    def test_parse_array(self) -> None:
        result = JsonService.parse("[1, 2, 3]")
        assert result == [1, 2, 3]

    def test_parse_invalid(self) -> None:
        with pytest.raises(json.JSONDecodeError):
            JsonService.parse("not json")


class TestJsonServiceFormat:
    def test_format_pretty(self) -> None:
        result = JsonService.format('{"a":1,"b":2}')
        assert "  " in result
        assert result.endswith("\n")

    def test_format_sort_keys(self) -> None:
        result = JsonService.format('{"b":1,"a":2}', sort_keys=True)
        assert result.index("a") < result.index("b")

    def test_format_custom_indent(self) -> None:
        result = JsonService.format('{"a":1}', indent=4)
        assert "    " in result


class TestJsonServiceValidate:
    def test_valid_json(self) -> None:
        result = JsonService.validate('{"a": 1}')
        assert result.valid is True

    def test_invalid_json(self) -> None:
        result = JsonService.validate("{invalid}")
        assert result.valid is False
        assert result.errors


class TestJsonServiceMinify:
    def test_minify(self) -> None:
        result = JsonService.minify('{"a": 1, "b": 2}')
        assert " " not in result.strip()


class TestJsonServiceSortKeys:
    def test_sort_keys(self) -> None:
        result = JsonService.sort_keys('{"c": 3, "a": 1, "b": 2}')
        assert result.index("a") < result.index("c")
        assert result.endswith("\n")


class TestJsonServiceDiff:
    def test_identical(self) -> None:
        result = JsonService.diff('{"a": 1}', '{"a": 1}')
        assert not result["added"]
        assert not result["removed"]
        assert not result["changed"]

    def test_added(self) -> None:
        result = JsonService.diff('{"a": 1}', '{"a": 1, "b": 2}')
        assert "b" in result["added"]

    def test_removed(self) -> None:
        result = JsonService.diff('{"a": 1, "b": 2}', '{"a": 1}')
        assert "b" in result["removed"]

    def test_changed(self) -> None:
        result = JsonService.diff('{"a": 1}', '{"a": 2}')
        assert len(result["changed"]) >= 1

    def test_type_change(self) -> None:
        result = JsonService.diff('{"a": 1}', '{"a": "1"}')
        assert len(result["changed"]) >= 1

    def test_list_diff(self) -> None:
        result = JsonService.diff("[1, 2]", "[1, 3]")
        assert len(result["changed"]) >= 1


class TestJsonServiceQuery:
    def test_query_nested(self) -> None:
        data = '{"a": {"b": {"c": 42}}}'
        assert JsonService.query(data, "a.b.c") == 42

    def test_query_array(self) -> None:
        data = '{"items": [10, 20, 30]}'
        assert JsonService.query(data, "items[1]") == 20

    def test_query_missing_key(self) -> None:
        data = '{"a": 1}'
        with pytest.raises(KeyError):
            JsonService.query(data, "b")

    def test_query_invalid_index(self) -> None:
        data = '{"items": [10, 20]}'
        with pytest.raises(KeyError):
            JsonService.query(data, "items.abc")

    def test_query_cannot_traverse(self) -> None:
        data = '{"a": 42}'
        with pytest.raises(KeyError):
            JsonService.query(data, "a.b")
