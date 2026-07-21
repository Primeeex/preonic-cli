"""File management service — copy, move, delete, inspect, and search files."""

from __future__ import annotations

import fnmatch
import hashlib
import os
import shutil
import time
from pathlib import Path
from typing import Any

from preonic.exceptions import CommandError, FilesystemError

__all__ = [
    "FileService",
]

_READ_CHUNK = 8192


def _human_size(nbytes: float) -> str:
    """Return a human-readable size string."""
    for unit in ("B", "KiB", "MiB", "GiB", "TiB", "PiB"):
        if abs(nbytes) < 1024:
            return f"{nbytes:.1f} {unit}" if unit != "B" else f"{nbytes} B"
        nbytes /= 1024
    return f"{nbytes:.1f} EiB"


class FileService:
    """Static helpers for common file operations."""

    # ── copy / move / delete ──────────────────────────────────────────

    @staticmethod
    def copy(
        source: str,
        dest: str,
        *,
        recursive: bool = False,
        overwrite: bool = False,
    ) -> dict[str, Any]:
        src = Path(source).resolve()
        dst = Path(dest).resolve()

        if not src.exists():
            raise FilesystemError(f"Source does not exist: {source}")

        if src.is_dir():
            if not recursive:
                raise FilesystemError(f"Source is a directory. Use --recursive to copy '{source}'.")
            if dst.exists() and not overwrite:
                raise FilesystemError(
                    f"Destination already exists: {dest}. Use --overwrite to replace."
                )
            shutil.copytree(src, dst, dirs_exist_ok=overwrite)
        else:
            if dst.exists() and dst.is_dir():
                dst = dst / src.name
            if dst.exists() and not overwrite:
                raise FilesystemError(
                    f"Destination already exists: {dst}. Use --overwrite to replace."
                )
            shutil.copy2(src, dst)

        return {
            "source": str(src),
            "destination": str(dst),
            "type": "directory" if src.is_dir() else "file",
            "recursive": recursive,
        }

    @staticmethod
    def move(
        source: str,
        dest: str,
        *,
        overwrite: bool = False,
    ) -> dict[str, Any]:
        src = Path(source).resolve()
        dst = Path(dest).resolve()

        if not src.exists():
            raise FilesystemError(f"Source does not exist: {source}")

        if dst.exists() and not overwrite:
            raise FilesystemError(
                f"Destination already exists: {dest}. Use --overwrite to replace."
            )

        shutil.move(str(src), str(dst))
        return {
            "source": str(src),
            "destination": str(dst),
            "type": "directory" if dst.is_dir() else "file",
        }

    @staticmethod
    def delete(
        path: str,
        *,
        recursive: bool = False,
    ) -> dict[str, Any]:
        target = Path(path).resolve()

        if not target.exists():
            raise FilesystemError(f"Path does not exist: {path}")

        if target.is_symlink():
            raise FilesystemError(
                f"Refusing to follow symlink: {path}. Unlink the symlink directly instead."
            )

        if target.is_dir():
            if not recursive:
                raise FilesystemError(f"'{path}' is a directory. Use --recursive to delete.")
            shutil.rmtree(target)
        else:
            target.unlink()

        return {
            "path": str(target),
            "deleted": True,
            "type": "directory" if target.is_dir() else "file",
            "recursive": recursive,
        }

    # ── touch / size ──────────────────────────────────────────────────

    @staticmethod
    def touch(path: str) -> dict[str, Any]:
        p = Path(path).resolve()

        if p.exists():
            p.touch()
            action = "updated"
        else:
            p.parent.mkdir(parents=True, exist_ok=True)
            p.touch()
            action = "created"

        st = p.stat()
        return {
            "path": str(p),
            "action": action,
            "size": st.st_size,
            "modified": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(st.st_mtime)),
        }

    @staticmethod
    def size(path: str) -> dict[str, Any]:
        p = Path(path).resolve()

        if not p.exists():
            raise FilesystemError(f"Path does not exist: {path}")

        if p.is_file():
            st = p.stat()
            total = st.st_size
            return {
                "path": str(p),
                "type": "file",
                "size_bytes": total,
                "size_human": _human_size(total),
            }

        total = 0
        file_count = 0
        dir_count = 0
        for entry in p.rglob("*"):
            if entry.is_file():
                total += entry.stat().st_size
                file_count += 1
            elif entry.is_dir():
                dir_count += 1

        return {
            "path": str(p),
            "type": "directory",
            "size_bytes": total,
            "size_human": _human_size(total),
            "files": file_count,
            "directories": dir_count,
        }

    # ── checksum ──────────────────────────────────────────────────────

    @staticmethod
    def checksum(
        path: str,
        algorithm: str = "sha256",
    ) -> dict[str, Any]:
        p = Path(path).resolve()

        if not p.exists():
            raise FilesystemError(f"File not found: {path}")
        if not p.is_file():
            raise FilesystemError(f"Not a file: {path}")

        algo = algorithm.lower()
        try:
            h = hashlib.new(algo)
        except ValueError as exc:
            raise CommandError(
                f"Unsupported algorithm: {algo}. "
                f"Available: {', '.join(sorted(hashlib.algorithms_guaranteed))}"
            ) from exc

        file_size = 0
        try:
            with open(p, "rb") as f:
                while chunk := f.read(_READ_CHUNK):
                    h.update(chunk)
                    file_size += len(chunk)
        except OSError as exc:
            raise CommandError(f"Failed to read file: {exc}") from exc

        return {
            "file": str(p),
            "algorithm": algo,
            "hash": h.hexdigest(),
            "size_bytes": file_size,
            "size_human": _human_size(file_size),
        }

    # ── head / tail ───────────────────────────────────────────────────

    @staticmethod
    def head(path: str, lines: int = 10) -> dict[str, Any]:
        p = Path(path).resolve()

        if not p.exists():
            raise FilesystemError(f"File not found: {path}")
        if not p.is_file():
            raise FilesystemError(f"Not a file: {path}")

        try:
            with open(p, encoding="utf-8", errors="replace") as f:
                result_lines = [f.readline() for _ in range(lines)]
                result_lines = [ln for ln in result_lines if ln]
        except OSError as exc:
            raise CommandError(f"Failed to read file: {exc}") from exc

        return {
            "file": str(p),
            "lines_requested": lines,
            "lines_returned": len(result_lines),
            "content": "".join(result_lines),
        }

    @staticmethod
    def tail(path: str, lines: int = 10) -> dict[str, Any]:
        p = Path(path).resolve()

        if not p.exists():
            raise FilesystemError(f"File not found: {path}")
        if not p.is_file():
            raise FilesystemError(f"Not a file: {path}")

        try:
            with open(p, encoding="utf-8", errors="replace") as f:
                all_lines = f.readlines()
        except OSError as exc:
            raise CommandError(f"Failed to read file: {exc}") from exc

        tail_lines = all_lines[-lines:] if len(all_lines) >= lines else all_lines

        return {
            "file": str(p),
            "lines_requested": lines,
            "lines_returned": len(tail_lines),
            "total_lines": len(all_lines),
            "content": "".join(tail_lines),
        }

    # ── find / rename / duplicate ─────────────────────────────────────

    @staticmethod
    def find(
        root: str,
        pattern: str = "*",
        *,
        name_only: bool = False,
    ) -> dict[str, Any]:
        root_path = Path(root).resolve()

        if not root_path.exists():
            raise FilesystemError(f"Root path does not exist: {root}")
        if not root_path.is_dir():
            raise FilesystemError(f"Root path is not a directory: {root}")

        matches: list[dict[str, str | bool]] = []
        try:
            for entry in root_path.rglob("*"):
                if fnmatch.fnmatch(entry.name, pattern):
                    matches.append(
                        {
                            "path": str(entry),
                            "name": entry.name,
                            "is_dir": entry.is_dir(),
                        }
                    )
        except PermissionError as exc:
            raise CommandError(f"Permission denied: {exc}") from exc

        return {
            "root": str(root_path),
            "pattern": pattern,
            "name_only": name_only,
            "count": len(matches),
            "matches": matches,
        }

    @staticmethod
    def rename(source: str, dest: str) -> dict[str, Any]:
        src = Path(source).resolve()
        dst = Path(dest).resolve()

        if not src.exists():
            raise FilesystemError(f"Source does not exist: {source}")
        if dst.exists():
            raise FilesystemError(f"Destination already exists: {dest}")

        src.rename(dst)

        return {
            "source": str(src),
            "destination": str(dst),
        }

    @staticmethod
    def duplicate(path: str, dest: str) -> dict[str, Any]:
        src = Path(path).resolve()
        dst = Path(dest).resolve()

        if not src.exists():
            raise FilesystemError(f"Source does not exist: {path}")
        if dst.exists():
            raise FilesystemError(f"Destination already exists: {dest}")

        shutil.copy2(src, dst)

        return {
            "source": str(src),
            "destination": str(dst),
            "size_bytes": dst.stat().st_size,
            "size_human": _human_size(dst.stat().st_size),
        }

    # ── info ──────────────────────────────────────────────────────────

    @staticmethod
    def info(path: str) -> dict[str, Any]:
        p = Path(path).resolve()

        if not p.exists():
            raise FilesystemError(f"Path does not exist: {path}")

        st = p.stat()
        result: dict[str, Any] = {
            "name": p.name,
            "path": str(p),
            "parent": str(p.parent),
            "type": "directory" if p.is_dir() else ("symlink" if p.is_symlink() else "file"),
            "exists": True,
            "size_bytes": st.st_size if p.is_file() else None,
            "size_human": _human_size(st.st_size) if p.is_file() else None,
            "owner_uid": st.st_uid,
            "mode": oct(st.st_mode),
            "mode_decimal": st.st_mode,
            "created": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(st.st_ctime)),
            "modified": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(st.st_mtime)),
            "accessed": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(st.st_atime)),
            "readable": os.access(p, os.R_OK),
            "writable": os.access(p, os.W_OK),
            "executable": os.access(p, os.X_OK),
            "is_absolute": p.is_absolute(),
            "suffix": p.suffix,
            "stem": p.stem,
        }

        if p.is_symlink():
            result["symlink_target"] = str(p.resolve())

        if p.is_dir():
            children = list(p.iterdir())
            result["child_count"] = len(children)
            result["child_files"] = sum(1 for c in children if c.is_file())
            result["child_dirs"] = sum(1 for c in children if c.is_dir())

        return result
