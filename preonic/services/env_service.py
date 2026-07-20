"""Environment variable service."""

from __future__ import annotations

import os
import re
from pathlib import Path
from typing import Any

from preonic.exceptions import CommandError

__all__ = [
    "EnvService",
]


class EnvService:
    """List, search, export, and compare environment variables."""

    @staticmethod
    def list() -> dict[str, Any]:
        """List all environment variables."""
        env = dict(os.environ)
        return {
            "variables": env,
            "count": len(env),
        }

    @staticmethod
    def search(pattern: str) -> dict[str, Any]:
        """Search environment variables by name or value using a regex pattern."""
        try:
            regex = re.compile(pattern, re.IGNORECASE)
        except re.error as e:
            raise CommandError(f"Invalid regex pattern: {e}") from e

        matches: dict[str, str] = {}
        for key, value in os.environ.items():
            if regex.search(key) or regex.search(value):
                matches[key] = value

        return {
            "pattern": pattern,
            "matches": matches,
            "count": len(matches),
        }

    @staticmethod
    def export(
        filepath: str | Path | None = None,
        fmt: str = "shell",
    ) -> dict[str, Any]:
        """Export environment variables to a file or return as formatted string."""
        env = dict(os.environ)
        fmt = fmt.lower()

        if fmt == "shell":
            lines = [f'export {k}="{_shell_escape(v)}"' for k, v in sorted(env.items())]
            content = "\n".join(lines) + "\n"
        elif fmt == "json":
            import json

            content = json.dumps(env, indent=2, sort_keys=True) + "\n"
        elif fmt == "dotenv":
            lines = [f"{k}={_shell_escape(v)}" for k, v in sorted(env.items())]
            content = "\n".join(lines) + "\n"
        elif fmt == "powershell":
            lines = [f'$env:{k}="{v}"' for k, v in sorted(env.items())]
            content = "\n".join(lines) + "\n"
        else:
            raise CommandError(
                f"Unsupported format: {fmt}. Use 'shell', 'json', 'dotenv', or 'powershell'."
            )

        if filepath is not None:
            p = Path(filepath)
            try:
                p.write_text(content, encoding="utf-8")
            except OSError as e:
                raise CommandError(f"Failed to write file: {e}") from e
            return {
                "file": str(p),
                "format": fmt,
                "count": len(env),
            }

        return {
            "content": content,
            "format": fmt,
            "count": len(env),
        }

    @staticmethod
    def compare(
        vars1: dict[str, str],
        vars2: dict[str, str],
    ) -> dict[str, Any]:
        """Compare two sets of environment variables."""
        keys1 = set(vars1.keys())
        keys2 = set(vars2.keys())

        only_in_1 = sorted(keys1 - keys2)
        only_in_2 = sorted(keys2 - keys1)
        common = sorted(keys1 & keys2)

        changed: list[dict[str, Any]] = []
        unchanged: list[str] = []
        for key in common:
            if vars1[key] != vars2[key]:
                changed.append(
                    {
                        "key": key,
                        "value1": vars1[key],
                        "value2": vars2[key],
                    }
                )
            else:
                unchanged.append(key)

        return {
            "only_in_first": {k: vars1[k] for k in only_in_1},
            "only_in_second": {k: vars2[k] for k in only_in_2},
            "changed": changed,
            "unchanged": unchanged,
            "identical": not only_in_1 and not only_in_2 and not changed,
            "summary": {
                "only_in_first": len(only_in_1),
                "only_in_second": len(only_in_2),
                "changed": len(changed),
                "unchanged": len(unchanged),
            },
        }


def _shell_escape(value: str) -> str:
    """Escape a value for safe use in shell export statements."""
    return value.replace("\\", "\\\\").replace('"', '\\"').replace("$", "\\$").replace("`", "\\`")
