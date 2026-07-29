"""Log service — read, search, follow, and analyze log files."""

from __future__ import annotations

import gzip
import json
import re
import time
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from preonic.exceptions import CommandError

__all__ = [
    "LogService",
]

# Patterns for common log timestamp formats
_SYSLOG_RE = re.compile(
    r"^(?P<month>\w{3})\s+(?P<day>\d{1,2})\s+(?P<time>\d{2}:\d{2}:\d{2})",
)
_PYTHON_RE = re.compile(
    r"^(?P<datetime>\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2}:\d{2}(?:,\d{3})?)",
)
_ISO_RE = re.compile(
    r"^(?P<datetime>\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:?\d{2})?)",
)
_STANDARD_RE = re.compile(
    r"^\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2}:\d{2}",
)

_LEVEL_KEYWORDS = {
    "TRACE",
    "DEBUG",
    "INFO",
    "NOTICE",
    "WARNING",
    "WARN",
    "ERROR",
    "ERR",
    "CRITICAL",
    "FATAL",
    "ALERT",
    "EMERG",
    "EMERGENCY",
}


class LogService:
    """Read, search, follow, and analyze log files."""

    # ── file reading helpers ────────────────────────────────────────────

    @staticmethod
    def _open_text(path: Path) -> Any:
        """Open a file for reading, supporting gzipped files."""
        if path.suffix == ".gz":
            return gzip.open(path, "rt", encoding="utf-8", errors="replace")
        return open(path, encoding="utf-8", errors="replace")

    @staticmethod
    def _iter_lines(path: Path) -> list[str]:
        """Read all lines from a (possibly gzipped) log file."""
        p = Path(path)
        if not p.exists():
            raise CommandError(f"File not found: {p}")
        if not p.is_file():
            raise CommandError(f"Not a file: {p}")
        if p.suffix == ".gz":
            with gzip.open(p, "rt", encoding="utf-8", errors="replace") as fh:
                return list(fh)
        with open(p, encoding="utf-8", errors="replace") as fh:
            return list(fh)

    # ── level detection ─────────────────────────────────────────────────

    @staticmethod
    def _detect_level(line: str) -> str | None:
        """Detect the log level from a single line.

        Supports JSON logs (``{"level": "ERROR", ...}``), syslog, and
        standard Python / framework log formats.
        """
        stripped = line.strip()
        if not stripped:
            return None

        # JSON log: try to parse the entire line as JSON
        if stripped.startswith("{"):
            try:
                obj = json.loads(stripped)
                if isinstance(obj, dict):
                    for key in ("level", "severity", "loglevel", "log_level", "lvl"):
                        val = obj.get(key)
                        if isinstance(val, str):
                            return val.upper()
            except (json.JSONDecodeError, ValueError):
                pass

        upper = stripped.upper()
        for keyword in _LEVEL_KEYWORDS:
            # Match with common surrounding delimiters
            for pattern in (
                f"[{keyword}]",
                f" {keyword} ",
                f" {keyword}-",
                f"-{keyword} ",
                f".{keyword}.",
                f":{keyword}:",
                f" {keyword}:",
                f"\t{keyword}\t",
                f"\t{keyword} ",
            ):
                if pattern in f" {upper} ":
                    return keyword

        # Fallback: look for level after a dash or colon in structured lines
        for sep in (" - ", " | ", "]: ", "]:", " : "):
            idx = upper.find(sep)
            if idx != -1:
                candidate = upper[idx + len(sep) :].split()[0:1]
                if candidate and candidate[0] in _LEVEL_KEYWORDS:
                    return candidate[0]
        return None

    # ── public API ──────────────────────────────────────────────────────

    @classmethod
    def read_file(
        cls,
        path: str,
        lines: int = 50,
        *,
        level: str | None = None,
    ) -> dict[str, Any]:
        """Read the last *lines* entries from a log file.

        Parameters
        ----------
        path:
            Path to the log file.
        lines:
            Number of lines to return (from the tail).
        level:
            If provided, only return lines matching this log level.
        """
        p = Path(path)
        all_lines = cls._iter_lines(p)
        total = len(all_lines)

        if level is not None:
            target = level.upper()
            filtered = [line for line in all_lines if cls._detect_level(line) == target]
            result_lines = filtered[-lines:] if len(filtered) >= lines else filtered
            matched = len(filtered)
        else:
            result_lines = all_lines[-lines:] if len(all_lines) >= lines else all_lines
            matched = total

        return {
            "file": str(p),
            "total_lines": total,
            "lines_returned": len(result_lines),
            "lines_matched": matched,
            "level_filter": level.upper() if level else None,
            "content": "".join(result_lines),
        }

    @classmethod
    def search(
        cls,
        path: str,
        pattern: str,
        *,
        ignore_case: bool = True,
    ) -> dict[str, Any]:
        """Search a log file for lines matching *pattern*.

        Parameters
        ----------
        path:
            Path to the log file.
        pattern:
            Regex pattern to search for.
        ignore_case:
            Perform case-insensitive matching.
        """
        p = Path(path)
        all_lines = cls._iter_lines(p)
        flags = re.IGNORECASE if ignore_case else 0
        try:
            regex = re.compile(pattern, flags)
        except re.error as exc:
            raise CommandError(f"Invalid regex pattern: {exc}") from exc

        matched_lines: list[dict[str, Any]] = []
        for idx, line in enumerate(all_lines, start=1):
            if regex.search(line):
                matched_lines.append({"line_number": idx, "content": line.rstrip("\n\r")})

        return {
            "file": str(p),
            "pattern": pattern,
            "ignore_case": ignore_case,
            "total_lines": len(all_lines),
            "matches": len(matched_lines),
            "results": matched_lines,
        }

    @classmethod
    def follow(cls, path: str) -> None:
        """Tail -f style following — prints new lines until interrupted.

        Parameters
        ----------
        path:
            Path to the log file.
        """
        p = Path(path)
        if not p.exists():
            raise CommandError(f"File not found: {p}")
        if not p.is_file():
            raise CommandError(f"Not a file: {p}")

        with cls._open_text(p) as fh:
            # Seek to end
            fh.seek(0, 2)
            while True:
                line = fh.readline()
                if not line:
                    time.sleep(0.2)
                    continue
                print(line, end="", flush=True)

    @classmethod
    def analyze(cls, path: str) -> dict[str, Any]:
        """Analyze a log file and return statistics.

        Returns level distribution, time range, top messages, and
        average lines per minute.
        """
        p = Path(path)
        all_lines = cls._iter_lines(p)
        total = len(all_lines)

        if total == 0:
            return {
                "file": str(p),
                "total_lines": 0,
                "level_distribution": {},
                "time_range": None,
                "top_messages": [],
                "avg_lines_per_minute": 0.0,
            }

        # Level distribution
        level_counter: Counter[str] = Counter()
        for line in all_lines:
            detected = cls._detect_level(line)
            if detected:
                level_counter[detected] += 1

        # Timestamp extraction for time range
        first_dt: datetime | None = None
        last_dt: datetime | None = None
        timestamps: list[datetime] = []

        for line in all_lines:
            dt = cls._extract_timestamp(line)
            if dt is not None:
                timestamps.append(dt)

        if timestamps:
            first_dt = timestamps[0]
            last_dt = timestamps[-1]

        # Time range
        time_range: dict[str, str | float] | None = None
        duration_seconds = 0.0
        if first_dt is not None and last_dt is not None:
            duration_seconds = (last_dt - first_dt).total_seconds()
            time_range = {
                "first": first_dt.isoformat(),
                "last": last_dt.isoformat(),
                "duration_seconds": round(duration_seconds, 3),
            }

        # Average lines per minute
        avg_lpm = 0.0
        if duration_seconds > 0:
            avg_lpm = total / (duration_seconds / 60.0)

        # Top messages: strip timestamp and level, count duplicates
        msg_counter: Counter[str] = Counter()
        for line in all_lines:
            cleaned = cls._strip_prefix(line.strip())
            if cleaned:
                msg_counter[cleaned] += 1

        top_messages = [
            {"message": msg, "count": count} for msg, count in msg_counter.most_common(10)
        ]

        return {
            "file": str(p),
            "total_lines": total,
            "level_distribution": dict(level_counter.most_common()),
            "time_range": time_range,
            "top_messages": top_messages,
            "avg_lines_per_minute": round(avg_lpm, 2),
        }

    # ── private helpers ─────────────────────────────────────────────────

    @staticmethod
    def _extract_timestamp(line: str) -> datetime | None:
        """Best-effort timestamp extraction from a log line."""
        stripped = line.strip()

        # ISO 8601
        m = _ISO_RE.match(stripped)
        if m:
            ts = m.group("datetime")
            try:
                return datetime.fromisoformat(ts.replace("Z", "+00:00"))
            except ValueError:
                pass

        # Python-style: 2024-01-15 10:30:00,123
        m = _PYTHON_RE.match(stripped)
        if m:
            ts = m.group("datetime")
            for fmt in ("%Y-%m-%d %H:%M:%S,%f", "%Y-%m-%d %H:%M:%S.%f", "%Y-%m-%d %H:%M:%S"):
                try:
                    return datetime.strptime(ts, fmt).replace(tzinfo=UTC)
                except ValueError:
                    continue

        # Syslog: Jan 15 10:30:00
        m = _SYSLOG_RE.match(stripped)
        if m:
            raw = f"{m.group('month')} {m.group('day')} {m.group('time')}"
            try:
                dt = datetime.strptime(raw, "%b %d %H:%M:%S")
                return dt.replace(year=datetime.now().year, tzinfo=UTC)
            except ValueError:
                pass

        # Simple YYYY-MM-DD HH:MM:SS
        m = _STANDARD_RE.match(stripped)
        if m:
            try:
                return datetime.strptime(stripped[:19], "%Y-%m-%d %H:%M:%S").replace(tzinfo=UTC)
            except ValueError:
                pass

        return None

    @staticmethod
    def _strip_prefix(line: str) -> str:
        """Strip leading timestamp and level prefix from a log line."""
        # Remove common timestamp prefixes
        for regex in (_ISO_RE, _PYTHON_RE, _STANDARD_RE, _SYSLOG_RE):
            m = regex.match(line)
            if m:
                line = line[m.end() :].lstrip(" -|:")
                break
        # Remove leading level indicators
        for sep in ("[", "]", "-", "|", ":", " "):
            line = line.lstrip(sep)
        for keyword in _LEVEL_KEYWORDS:
            upper = line.upper()
            if upper.startswith(keyword):
                line = line[len(keyword) :].lstrip(" -|:")
                break
        return line.strip()
