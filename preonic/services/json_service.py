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
        """Query a JSON value by dot-notation key."""
        data = json.loads(text)
        parts = key.split(".")
        current: Any = data
        for part in parts:
            if isinstance(current, dict):
                if part not in current:
                    raise KeyError(f"Key not found: {key}")
                current = current[part]
            elif isinstance(current, list):
                try:
                    idx = int(part)
                except ValueError:
                    raise KeyError(f"Cannot index list with non-integer: {part}") from None
                current = current[idx]
            else:
                raise KeyError(f"Cannot traverse into {type(current).__name__}: {part}")
        return current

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
