"""Environment detection and system capability service."""

from __future__ import annotations

import importlib.metadata
import os
import shutil
import sys
import tempfile
from typing import Any

from preonic.log import get_logger
from preonic.utils.paths import get_cache_dir, get_config_dir, get_data_dir, get_log_dir
from preonic.utils.system import get_platform_info, get_terminal_size, is_terminal

__all__ = [
    "EnvironmentService",
]

log = get_logger(__name__)


class EnvironmentService:
    """Detects runtime environment capabilities and system properties."""

    @staticmethod
    def terminal_size() -> tuple[int, int]:
        return get_terminal_size()

    @staticmethod
    def is_terminal() -> bool:
        return is_terminal()

    @staticmethod
    def has_color_support() -> bool:
        """Return True if the terminal likely supports color."""
        if not is_terminal():
            return False
        term = os.environ.get("TERM", "")
        colorterm = os.environ.get("COLORTERM", "")
        if colorterm.lower() in ("truecolor", "24bit"):
            return True
        return "color" in term

    @staticmethod
    def has_unicode_support() -> bool:
        """Return True if the terminal likely supports Unicode."""
        if not is_terminal():
            return False
        encoding = getattr(sys.stdout, "encoding", "") or ""
        return encoding.lower() in ("utf-8", "utf8")

    @staticmethod
    def disk_free_bytes(path: Any = None) -> int | None:
        """Return free disk space in bytes, or None on failure."""
        target = str(path or os.getcwd())
        try:
            usage = shutil.disk_usage(target)
            return usage.free
        except OSError:
            return None

    @staticmethod
    def temp_directory() -> str:
        return tempfile.gettempdir()

    @staticmethod
    def important_env_vars() -> dict[str, str | None]:
        """Return a subset of important environment variables."""
        var_names = [
            "HOME",
            "USER",
            "SHELL",
            "LANG",
            "LC_ALL",
            "PATH",
            "EDITOR",
            "VISUAL",
            "PREONIC_LOGGING__LEVEL",
            "PREONIC_OUTPUT__JSON",
        ]
        return {k: os.environ.get(k) for k in var_names}

    @staticmethod
    def optional_dependencies() -> dict[str, str]:
        """Check for optional dependencies and return their versions."""
        optional = ["click", "httpx", "requests", "aiohttp"]
        result: dict[str, str] = {}
        for name in optional:
            try:
                result[name] = importlib.metadata.version(name)
            except importlib.metadata.PackageNotFoundError:
                result[name] = "not installed"
        return result

    @staticmethod
    def directory_info() -> dict[str, str]:
        """Return preonic directory paths."""
        return {
            "config": str(get_config_dir()),
            "data": str(get_data_dir()),
            "cache": str(get_cache_dir()),
            "logs": str(get_log_dir()),
        }

    @staticmethod
    def full_info() -> dict[str, Any]:
        """Return all environment information."""
        cols, rows = get_terminal_size()
        return {
            "platform": get_platform_info(),
            "terminal": {"columns": cols, "rows": rows, "is_tty": is_terminal()},
            "color_support": EnvironmentService.has_color_support(),
            "unicode_support": EnvironmentService.has_unicode_support(),
            "disk_free_bytes": EnvironmentService.disk_free_bytes(),
            "temp_directory": EnvironmentService.temp_directory(),
            "directories": EnvironmentService.directory_info(),
            "environment": EnvironmentService.important_env_vars(),
            "optional_dependencies": EnvironmentService.optional_dependencies(),
        }
