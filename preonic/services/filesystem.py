"""Reusable file system services.

Provides safe, high-level operations for working with files and directories
that are shared across many command groups.
"""

from __future__ import annotations

import contextlib
import fnmatch
import hashlib
import os
import shutil
import stat
import tempfile
from pathlib import Path

from preonic.exceptions import FilesystemError
from preonic.log import get_logger
from preonic.models.results import FileInfo

__all__ = [
    "atomic_write",
    "copy_file",
    "create_temp_dir",
    "file_info",
    "filter_files",
    "hash_file",
    "is_readable",
    "is_writable",
    "move_file",
    "safe_delete",
    "walk_directory",
]

log = get_logger(__name__)


def walk_directory(
    root: Path,
    *,
    include: list[str] | None = None,
    exclude: list[str] | None = None,
    ignore_hidden: bool = False,
) -> list[Path]:
    """Recursively walk *root* and return matching file paths.

    Parameters
    ----------
    root:
        The directory to walk.
    include:
        Glob patterns to include (e.g. ``["*.py"]``). If ``None``, all files match.
    exclude:
        Glob patterns to exclude (e.g. ``["*.pyc"]``).
    ignore_hidden:
        When ``True``, skip dotfiles and dot-directories.
    """
    results: list[Path] = []
    if not root.is_dir():
        return results
    for dirpath, dirnames, filenames in os.walk(root):
        if ignore_hidden:
            dirnames[:] = [d for d in dirnames if not d.startswith(".")]
            filenames = [f for f in filenames if not f.startswith(".")]
        for filename in filenames:
            path = Path(dirpath) / filename
            rel = path.relative_to(root)
            if ignore_hidden and any(part.startswith(".") for part in rel.parts):
                continue
            if include and not any(fnmatch.fnmatch(str(rel), pat) for pat in include):
                continue
            if exclude and any(fnmatch.fnmatch(str(rel), pat) for pat in exclude):
                continue
            results.append(path)
    return results


def filter_files(
    paths: list[Path],
    *,
    include: list[str] | None = None,
    exclude: list[str] | None = None,
) -> list[Path]:
    """Filter a list of paths by glob patterns."""
    result: list[Path] = []
    for p in paths:
        if include and not any(fnmatch.fnmatch(p.name, pat) for pat in include):
            continue
        if exclude and any(fnmatch.fnmatch(p.name, pat) for pat in exclude):
            continue
        result.append(p)
    return result


def hash_file(
    path: Path,
    algorithm: str = "sha256",
    *,
    chunk_size: int = 8192,
) -> str:
    """Compute the hex digest of a file."""
    h = hashlib.new(algorithm)
    with open(path, "rb") as f:
        while True:
            chunk = f.read(chunk_size)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def atomic_write(
    path: Path,
    content: bytes | str,
    *,
    encoding: str = "utf-8",
) -> None:
    """Write *content* to *path* atomically via a temporary file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_path = tempfile.mkstemp(dir=path.parent, suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding=encoding) as f:
            if isinstance(content, bytes):
                f.buffer.write(content)
            else:
                f.write(content)
        shutil.move(tmp_path, path)
    except BaseException:
        with contextlib.suppress(OSError):
            os.unlink(tmp_path)
        raise


def safe_delete(path: Path) -> None:
    """Remove a file or directory tree, raising :class:`FilesystemError` on failure."""
    try:
        if path.is_dir():
            shutil.rmtree(path)
        else:
            path.unlink()
    except OSError as exc:
        raise FilesystemError(f"Failed to delete {path}: {exc}") from exc
    log.debug("Deleted %s", path)


def copy_file(src: Path, dst: Path, *, overwrite: bool = False) -> Path:
    """Copy *src* to *dst*, optionally overwriting existing files."""
    dst = _resolve_destination(src, dst, overwrite)
    try:
        if src.is_dir():
            shutil.copytree(src, dst)
        else:
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
    except OSError as exc:
        raise FilesystemError(f"Failed to copy {src} to {dst}: {exc}") from exc
    log.debug("Copied %s -> %s", src, dst)
    return dst


def move_file(src: Path, dst: Path, *, overwrite: bool = False) -> Path:
    """Move *src* to *dst*, optionally overwriting existing files."""
    dst = _resolve_destination(src, dst, overwrite)
    try:
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(src), str(dst))
    except OSError as exc:
        raise FilesystemError(f"Failed to move {src} to {dst}: {exc}") from exc
    log.debug("Moved %s -> %s", src, dst)
    return dst


def file_info(path: Path) -> FileInfo:
    """Collect metadata for a single file or directory."""
    try:
        st = path.stat()
    except OSError as exc:
        raise FilesystemError(f"Cannot stat {path}: {exc}") from exc
    return FileInfo(
        path=str(path),
        size=st.st_size if path.is_file() else 0,
        modified=__import__("datetime").datetime.fromtimestamp(st.st_mtime),
        created=__import__("datetime").datetime.fromtimestamp(st.st_ctime),
        is_dir=path.is_dir(),
        is_symlink=path.is_symlink(),
        permissions=stat.filemode(st.st_mode),
        extension=path.suffix.lower(),
    )


def is_readable(path: Path) -> bool:
    """Return ``True`` if *path* exists and is readable."""
    return path.exists() and os.access(path, os.R_OK)


def is_writable(path: Path) -> bool:
    """Return ``True`` if *path* is writable (or its parent if it doesn't exist)."""
    target = path if path.exists() else path.parent
    return os.access(target, os.W_OK)


def create_temp_dir() -> Path:
    """Create and return a temporary directory that the caller is responsible for."""
    return Path(tempfile.mkdtemp(prefix="preonic_"))


def _resolve_destination(src: Path, dst: Path, overwrite: bool) -> Path:
    if dst.is_dir():
        dst = dst / src.name
    if dst.exists() and not overwrite:
        raise FilesystemError(f"Destination already exists: {dst}")
    return dst
