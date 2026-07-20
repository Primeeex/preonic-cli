"""Cache management service."""

from __future__ import annotations

import os
import shutil
from datetime import UTC, datetime
from typing import Any

from preonic.log import get_logger
from preonic.utils.paths import get_cache_dir

if __name__ != "__main__":
    from preonic.utils.formatting import format_bytes

__all__ = [
    "CacheService",
]

log = get_logger(__name__)


class CacheService:
    """Provides high-level cache management operations."""

    @staticmethod
    def cache_dir() -> Any:
        """Return the cache directory path."""
        return get_cache_dir()

    @staticmethod
    def exists() -> bool:
        return get_cache_dir().exists()

    @staticmethod
    def info() -> dict[str, Any]:
        """Return detailed cache information."""
        cache_path = get_cache_dir()
        if not cache_path.exists():
            return {
                "path": str(cache_path),
                "exists": False,
                "total_size": 0,
                "file_count": 0,
                "directory_count": 0,
                "oldest_file": None,
                "newest_file": None,
            }

        total_size = 0
        file_count = 0
        dir_count = 0
        oldest_ts: float | None = None
        newest_ts: float | None = None

        for entry in cache_path.rglob("*"):
            if entry.is_file():
                file_count += 1
                try:
                    total_size += entry.stat().st_size
                    mtime = entry.stat().st_mtime
                    if oldest_ts is None or mtime < oldest_ts:
                        oldest_ts = mtime
                    if newest_ts is None or mtime > newest_ts:
                        newest_ts = mtime
                except OSError:
                    pass
            elif entry.is_dir():
                dir_count += 1

        return {
            "path": str(cache_path),
            "exists": True,
            "total_size": total_size,
            "file_count": file_count,
            "directory_count": dir_count,
            "oldest_file": datetime.fromtimestamp(oldest_ts, tz=UTC).isoformat()
            if oldest_ts
            else None,
            "newest_file": datetime.fromtimestamp(newest_ts, tz=UTC).isoformat()
            if newest_ts
            else None,
        }

    @staticmethod
    def stats() -> dict[str, Any]:
        """Return cache statistics."""
        info = CacheService.info()
        return {
            "total_size": info["total_size"],
            "total_size_human": format_bytes(info["total_size"]),
            "file_count": info["file_count"],
            "directory_count": info["directory_count"],
        }

    @staticmethod
    def clear() -> int:
        """Remove all contents of the cache directory.

        Returns the number of entries removed.
        """
        cache_path = get_cache_dir()
        if not cache_path.exists():
            return 0

        count = 0
        for entry in list(cache_path.iterdir()):
            try:
                if entry.is_dir():
                    shutil.rmtree(entry)
                else:
                    entry.unlink()
                count += 1
                log.debug("Removed cache entry: %s", entry)
            except OSError as exc:
                log.warning("Failed to remove %s: %s", entry, exc)
        return count

    @staticmethod
    def verify() -> list[dict[str, str]]:
        """Verify cache integrity.

        Returns a list of issues found (empty list means healthy).
        """
        cache_path = get_cache_dir()
        issues: list[dict[str, str]] = []

        if not cache_path.exists():
            return issues

        for entry in cache_path.rglob("*"):
            if entry.is_file():
                if not os.access(entry, os.R_OK):
                    issues.append(
                        {
                            "path": str(entry),
                            "issue": "not readable",
                        }
                    )
                try:
                    entry.stat()
                except OSError:
                    issues.append(
                        {
                            "path": str(entry),
                            "issue": "stat failed",
                        }
                    )

        return issues
