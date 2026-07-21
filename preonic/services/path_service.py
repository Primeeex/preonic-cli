"""Path manipulation service — normalize, resolve, split, and inspect paths."""

from __future__ import annotations

import stat
from pathlib import Path
from typing import Any

from preonic.exceptions import CommandError

__all__ = [
    "PathService",
]


class PathService:
    """Static helpers for path manipulation and inspection."""

    @staticmethod
    def normalize(path_str: str) -> str:
        """Normalize a path by resolving ``..`` and ``.`` components."""
        return str(Path(path_str))

    @staticmethod
    def absolute(path_str: str) -> str:
        """Return the absolute version of *path_str*."""
        return str(Path(path_str).resolve())

    @staticmethod
    def relative(path_str: str, start: str) -> str:
        """Return the relative path from *start* to *path_str*."""
        p = Path(path_str).resolve()
        s = Path(start).resolve()
        try:
            return str(p.relative_to(s))
        except ValueError as exc:
            raise CommandError(f"Path '{path_str}' is not relative to '{start}'") from exc

    @staticmethod
    def resolve(path_str: str) -> str:
        """Resolve symlinks and normalize the path."""
        p = Path(path_str).resolve()
        return str(p)

    @staticmethod
    def exists(path_str: str) -> bool:
        """Return ``True`` if *path_str* exists on disk."""
        return Path(path_str).exists()

    @staticmethod
    def join(*parts: str) -> str:
        """Join path components into a single path."""
        if not parts:
            raise CommandError("At least one path component is required")
        result = Path(parts[0])
        for part in parts[1:]:
            result = result / part
        return str(result)

    @staticmethod
    def split(path_str: str) -> dict[str, str]:
        """Split a path into its components."""
        p = Path(path_str)
        return {
            "path": str(p),
            "parent": str(p.parent),
            "name": p.name,
            "stem": p.stem,
            "suffix": p.suffix,
            "root": p.root,
            "drive": p.drive,
        }

    @staticmethod
    def info(path_str: str) -> dict[str, Any]:
        """Return detailed information about *path_str*."""
        p = Path(path_str)
        if not p.exists():
            raise CommandError(f"Path does not exist: {path_str}")

        try:
            st = p.stat()
        except OSError as exc:
            raise CommandError(f"Cannot stat path '{path_str}': {exc}") from exc

        is_link = p.is_symlink()
        link_target = None
        if is_link:
            try:
                link_target = str(p.resolve())
            except OSError:
                link_target = "broken"

        path_type = "unknown"
        if p.is_file():
            path_type = "file"
        elif p.is_dir():
            path_type = "directory"
        elif p.is_symlink():
            path_type = "symlink"

        return {
            "path": str(p.resolve()),
            "type": path_type,
            "exists": True,
            "size_bytes": st.st_size if path_type == "file" else 0,
            "permissions": stat.filemode(st.st_mode),
            "mode_octal": oct(st.st_mode),
            "owner_uid": st.st_uid,
            "group_gid": st.st_gid,
            "modified": st.st_mtime,
            "created": st.st_ctime,
            "accessed": st.st_atime,
            "is_symlink": is_link,
            "link_target": link_target,
            "parent": str(p.parent),
            "name": p.name,
            "stem": p.stem,
            "suffix": p.suffix,
        }
