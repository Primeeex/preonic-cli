"""JSON manipulation service."""

from __future__ import annotations

import json
from typing import Any

from preonic.models.validation import ValidationResult

__all__ = [
    "JsonService",
]


class JsonService:
    """Parse, format, validate, and transform JSON data."""

    @staticmethod
    def parse(text: str) -> Any:
        """Parse a JSON string and return the Python object."""
        return json.loads(text)

    @staticmethod
    def format(
        text: str,
        indent: int = 2,
        *,
        sort_keys: bool = False,
    ) -> str:
        """Pretty-print a JSON string."""
        data = json.loads(text)
        return json.dumps(data, indent=indent, sort_keys=sort_keys, ensure_ascii=False) + "\n"

    @staticmethod
    def validate(text: str) -> ValidationResult:
        """Validate a JSON string."""
        try:
            json.loads(text)
            return ValidationResult.ok("Valid JSON")
        except json.JSONDecodeError as exc:
            return ValidationResult.fail(str(exc))

    @staticmethod
    def minify(text: str) -> str:
        """Minify a JSON string (compact representation)."""
        data = json.loads(text)
        return json.dumps(data, separators=(",", ":"), ensure_ascii=False) + "\n"

    @staticmethod
    def sort_keys(text: str, *, reverse: bool = False) -> str:
        """Sort JSON object keys alphabetically."""
        data = json.loads(text)
        return json.dumps(data, indent=2, sort_keys=True, ensure_ascii=False) + "\n"

    @staticmethod
    def diff(a: str, b: str) -> dict[str, Any]:
        """Compare two JSON strings and return differences."""
        data_a = json.loads(a)
        data_b = json.loads(b)
        return JsonService._compare(data_a, data_b, path="")

    @staticmethod
    def query(text: str, key: str) -> Any:
        """Query a JSON value by dot-notation key with wildcard support.

        Supports `.key`, ``[index]``, and ``[*]`` (match all array elements).
        """
        import re

        data = json.loads(text)

        def _resolve(obj: Any, segment: str, rest: list[str]) -> Any:
            if segment == "[*]" and isinstance(obj, list):
                return [_resolve(item, rest[0], rest[1:]) if rest else item for item in obj]
            if segment.startswith("[") and segment.endswith("]"):
                inner = segment[1:-1]
                if inner == "*":
                    if isinstance(obj, list):
                        return [_resolve(item, rest[0], rest[1:]) if rest else item for item in obj]
                    raise KeyError(f"Cannot wildcard-index {type(obj).__name__}")
                try:
                    idx = int(inner)
                except ValueError:
                    raise KeyError(f"Invalid array index: {inner}") from None
                if not isinstance(obj, list) or idx < 0 or idx >= len(obj):
                    raise IndexError(f"Array index out of range: {inner}")
                return _resolve(obj[idx], rest[0], rest[1:]) if rest else obj[idx]
            if isinstance(obj, dict):
                if segment not in obj:
                    raise KeyError(f"Key not found: {segment}")
                return _resolve(obj[segment], rest[0], rest[1:]) if rest else obj[segment]
            raise KeyError(f"Cannot traverse into {type(obj).__name__}: {segment}")

        parts = re.findall(r"[^.\[\]]+|\[[^\]]*\]", key)
        if not parts:
            raise KeyError(f"Invalid key path: {key}")
        return _resolve(data, parts[0], parts[1:])

    @staticmethod
    def _compare(a: Any, b: Any, *, path: str) -> dict[str, Any]:
        diffs: dict[str, Any] = {"changed": {}, "added": {}, "removed": {}}
        if a == b:
            return diffs

        if type(a) is not type(b):
            diffs["changed"][path or "(root)"] = {"from": a, "to": b}
            return diffs

        if isinstance(a, dict):
            all_keys = set(a) | set(b)
            for key in sorted(all_keys):
                key_path = f"{path}.{key}" if path else key
                if key not in a:
                    diffs["added"][key_path] = b[key]
                elif key not in b:
                    diffs["removed"][key_path] = a[key]
                else:
                    sub = JsonService._compare(a[key], b[key], path=key_path)
                    diffs["changed"].update(sub["changed"])
                    diffs["added"].update(sub["added"])
                    diffs["removed"].update(sub["removed"])
        elif isinstance(a, list):
            max_len = max(len(a), len(b))
            for i in range(max_len):
                item_path = f"{path}[{i}]"
                if i >= len(a):
                    diffs["added"][item_path] = b[i]
                elif i >= len(b):
                    diffs["removed"][item_path] = a[i]
                else:
                    sub = JsonService._compare(a[i], b[i], path=item_path)
                    diffs["changed"].update(sub["changed"])
                    diffs["added"].update(sub["added"])
                    diffs["removed"].update(sub["removed"])
        else:
            diffs["changed"][path or "(root)"] = {"from": a, "to": b}

        return diffs
