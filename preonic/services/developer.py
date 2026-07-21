"""Developer utility service.

Provides UUID generation, hashing, base64 encoding/decoding,
timestamp conversion, regex testing, and .gitignore generation.
"""

from __future__ import annotations

import base64
import binascii
import datetime
import hashlib
import re
import uuid as _uuid
from pathlib import Path
from typing import Any

from preonic.exceptions import CommandError

__all__ = [
    "DeveloperService",
]


class DeveloperService:
    """Collection of developer-oriented utility operations."""

    @staticmethod
    def generate_uuid(version: int = 4, count: int = 1) -> list[str]:
        """Generate one or more UUIDs.

        Supports versions 1, 4, and 7 (if available).
        """
        uuids: list[str] = []
        for _ in range(count):
            if version == 1:
                uuids.append(str(_uuid.uuid1()))
            elif version == 4:
                uuids.append(str(_uuid.uuid4()))
            elif version == 7:
                raise CommandError(
                    "UUID v7 is not yet supported. Install the `uuid7` package for v7 support."
                )
            else:
                raise CommandError(f"Unsupported UUID version: {version}")
        return uuids

    @staticmethod
    def hash_data(
        data: str,
        algorithm: str = "sha256",
        *,
        file: str | Path | None = None,
    ) -> str:
        """Hash a string or file using the given algorithm."""
        algo = algorithm.lower()
        try:
            h = hashlib.new(algo)
        except ValueError as exc:
            raise CommandError(f"Unsupported hash algorithm: {algorithm}") from exc

        if file is not None:
            path = Path(file)
            if not path.exists():
                raise CommandError(f"File not found: {file}")
            h.update(path.read_bytes())
        else:
            h.update(data.encode("utf-8"))
        return h.hexdigest()

    @staticmethod
    def base64_encode(data: str, *, file: str | Path | None = None) -> str:
        """Base64-encode a string or file."""
        raw = Path(file).read_bytes() if file is not None else data.encode("utf-8")
        return base64.b64encode(raw).decode("ascii")

    @staticmethod
    def base64_decode(data: str) -> str:
        """Base64-decode a string."""
        try:
            return base64.b64decode(data).decode("utf-8")
        except (binascii.Error, UnicodeDecodeError) as exc:
            raise CommandError(f"Invalid base64 input: {exc}") from exc

    @staticmethod
    def available_algorithms() -> list[str]:
        """Return sorted list of available hash algorithms."""
        return sorted(hashlib.algorithms_available)

    @staticmethod
    def timestamp_convert(value: str) -> dict[str, Any]:
        """Convert a timestamp string to various representations.

        Accepts:
        - Unix timestamp (seconds or milliseconds)
        - ISO 8601 datetime string
        """
        # Try parsing as Unix timestamp
        try:
            ts = float(value)
            if ts > 1e12:
                ts /= 1000
            dt = datetime.datetime.fromtimestamp(ts, tz=datetime.UTC)
            return {
                "unix": int(ts),
                "unix_ms": int(ts * 1000),
                "iso": dt.isoformat(),
                "date": dt.strftime("%Y-%m-%d"),
                "time": dt.strftime("%H:%M:%S UTC"),
                "human": dt.strftime("%A, %B %d, %Y at %H:%M:%S UTC"),
            }
        except (ValueError, OSError):
            pass

        # Try parsing as ISO 8601
        try:
            dt = datetime.datetime.fromisoformat(value)
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=datetime.UTC)
            ts = dt.timestamp()
            return {
                "unix": int(ts),
                "unix_ms": int(ts * 1000),
                "iso": dt.isoformat(),
                "date": dt.strftime("%Y-%m-%d"),
                "time": dt.strftime("%H:%M:%S UTC"),
                "human": dt.strftime("%A, %B %d, %Y at %H:%M:%S UTC"),
            }
        except ValueError:
            pass

        raise CommandError(f"Cannot parse timestamp: {value}")

    @staticmethod
    def regex_test(pattern: str, test_string: str) -> dict[str, Any]:
        """Test a regex pattern against a string."""
        try:
            compiled = re.compile(pattern)
        except re.error as exc:
            return {"valid": False, "error": str(exc)}

        matches = compiled.findall(test_string)
        return {
            "valid": True,
            "pattern": pattern,
            "match_count": len(matches),
            "matches": [str(m) for m in matches] if matches else None,
            "full_match": bool(compiled.fullmatch(test_string)),
        }

    @staticmethod
    def gitignore_template(template: str) -> str | None:
        """Return a common .gitignore template by name."""
        templates = {
            "python": """# Byte-compiled / optimized / DLL files
__pycache__/
*.py[cod]
*$py.class

# Distribution / packaging
build/
dist/
*.egg-info/
.eggs/

# Virtual environments
.venv/
venv/
env/

# IDE
.idea/
.vscode/
*.swp
*.swo

# OS
.DS_Store
Thumbs.db

# Testing / Coverage
.coverage
htmlcov/
.pytest_cache/
.mypy_cache/
.ruff_cache/

# Environment
.env
.env.*
""",
            "node": """node_modules/
npm-debug.log*
yarn-debug.log*
yarn-error.log*

# Environment
.env
.env.*

# IDE
.idea/
.vscode/
*.swp

# OS
.DS_Store
Thumbs.db
""",
            "go": """# Binaries
*.exe
*.exe~
*.dll
*.so
*.dylib

# Test binary
*.test

# Coverage
*.out

# IDE
.idea/
.vscode/
*.swp

# OS
.DS_Store
""",
            "rust": """# Generated files
target/

# IDE
.idea/
.vscode/
*.swp

# OS
.DS_Store

# Coverage
**/*.gcov
""",
            "java": """# Compiled files
*.class

# Package files
*.jar
*.war
*.nar

# Build
target/
build/

# IDE
.idea/
*.iml
.vscode/
*.swp

# OS
.DS_Store
""",
        }
        return templates.get(template.lower())

    @staticmethod
    def available_gitignore_templates() -> list[str]:
        return ["python", "node", "go", "rust", "java"]
