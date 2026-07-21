"""Package metadata service."""

from __future__ import annotations

import importlib.metadata
from typing import Any

from preonic.constants import APP_DESCRIPTION, APP_NAME, APP_VERSION

__all__ = [
    "MetadataService",
]


class MetadataService:
    """Provides access to package metadata and project information."""

    @staticmethod
    def package_name() -> str:
        return APP_NAME

    @staticmethod
    def package_version() -> str:
        return APP_VERSION

    @staticmethod
    def description() -> str:
        return APP_DESCRIPTION

    @staticmethod
    def license_name() -> str:
        try:
            meta = importlib.metadata.metadata(APP_NAME)
            return str(meta.get("License", "MIT"))
        except (importlib.metadata.PackageNotFoundError, TypeError):
            return "MIT"

    @staticmethod
    def author() -> str:
        try:
            meta = importlib.metadata.metadata(APP_NAME)
            return str(meta.get("Author", "Preonic Contributors"))
        except (importlib.metadata.PackageNotFoundError, TypeError):
            return "Preonic Contributors"

    @staticmethod
    def project_urls() -> dict[str, str]:
        """Return project URLs from package metadata."""
        urls: dict[str, str] = {}
        try:
            meta = importlib.metadata.metadata(APP_NAME)
            for key in ("Home-page", "Project-URL"):
                val = meta.get(key)
                if val:
                    urls[key] = val
        except (importlib.metadata.PackageNotFoundError, TypeError):
            pass
        urls.setdefault("Repository", "https://github.com/preonic/preonic-cli")
        urls.setdefault("Documentation", "https://github.com/preonic/preonic-cli#readme")
        urls.setdefault("Issues", "https://github.com/preonic/preonic-cli/issues")
        return urls

    @staticmethod
    def all_info() -> dict[str, Any]:
        """Return all metadata as a dictionary."""
        return {
            "name": MetadataService.package_name(),
            "version": MetadataService.package_version(),
            "description": MetadataService.description(),
            "license": MetadataService.license_name(),
            "author": MetadataService.author(),
            "urls": MetadataService.project_urls(),
        }
