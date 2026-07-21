"""Version information service."""

from __future__ import annotations

import importlib.metadata
import subprocess
from pathlib import Path
from typing import Any

from preonic.constants import APP_VERSION
from preonic.log import get_logger
from preonic.utils.paths import get_config_dir

__all__ = [
    "VersionService",
]

log = get_logger(__name__)


class VersionService:
    """Collects and provides version-related information."""

    @staticmethod
    def app_version() -> str:
        """Return the application version string."""
        return APP_VERSION

    @staticmethod
    def python_version() -> str:
        """Return the Python version string."""
        import sys

        return sys.version

    @staticmethod
    def python_short_version() -> str:
        """Return a short Python version (e.g. ``3.12.1``)."""
        import sys

        return f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"

    @staticmethod
    def platform_string() -> str:
        """Return a human-readable platform string."""
        import platform

        return f"{platform.system()} {platform.release()} ({platform.machine()})"

    @staticmethod
    def install_path() -> str | None:
        """Return the path to the preonic package directory."""
        try:
            import preonic

            return str(Path(preonic.__file__).parent)
        except (ImportError, AttributeError, OSError):
            return None

    @staticmethod
    def config_path() -> str:
        """Return the configuration file path."""
        from preonic.constants import CONFIG_FILENAME

        return str(get_config_dir() / CONFIG_FILENAME)

    @staticmethod
    def dependencies() -> dict[str, str]:
        """Return a mapping of dependency names to their installed versions."""
        deps: dict[str, str] = {}
        for name in ("typer", "rich", "pydantic", "pyyaml"):
            try:
                ver = importlib.metadata.version(name)
            except importlib.metadata.PackageNotFoundError:
                ver = "not installed"
            deps[name] = ver
        return deps

    @staticmethod
    def git_commit() -> str | None:
        """Attempt to return the current git commit hash, or ``None``."""
        try:
            result = subprocess.run(
                ["git", "rev-parse", "--short", "HEAD"],
                capture_output=True,
                text=True,
                timeout=5,
                check=False,
            )
            if result.returncode == 0:
                return result.stdout.strip()
        except (subprocess.SubprocessError, FileNotFoundError):
            pass
        return None

    @staticmethod
    def full_info() -> dict[str, Any]:
        """Return all version information as a dictionary."""
        return {
            "app_version": APP_VERSION,
            "python_version": VersionService.python_short_version(),
            "python_full_version": VersionService.python_version(),
            "platform": VersionService.platform_string(),
            "install_path": VersionService.install_path(),
            "config_path": VersionService.config_path(),
            "dependencies": VersionService.dependencies(),
            "git_commit": VersionService.git_commit(),
        }
