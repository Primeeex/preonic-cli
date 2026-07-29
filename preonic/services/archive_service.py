"""Archive service — create, extract, and inspect zip and tar archives."""

from __future__ import annotations

import tarfile
import zipfile
from pathlib import Path
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from collections.abc import Callable

from preonic.exceptions import CommandError

__all__ = [
    "ArchiveService",
]


class ArchiveService:
    """Create, extract, and inspect zip and tar archives."""

    @staticmethod
    def _validate_sources(source_paths: list[str]) -> list[Path]:
        """Resolve and validate that every source path exists."""
        paths: list[Path] = []
        for raw in source_paths:
            p = Path(raw)
            if not p.exists():
                raise CommandError(f"Path not found: {raw}")
            paths.append(p)
        return paths

    @staticmethod
    def _resolve_output(output: str, *, overwrite: bool) -> Path:
        """Resolve output path and check for pre-existing file."""
        out = Path(output)
        if out.exists() and not overwrite:
            raise CommandError(f"Output file already exists: {out}. Use --overwrite to replace it.")
        out.parent.mkdir(parents=True, exist_ok=True)
        return out

    @staticmethod
    def _count_entries(archive_path: Path) -> tuple[int, int]:
        """Return (file_count, total_bytes) for a plain file."""
        stat = archive_path.stat()
        return 1, stat.st_size

    # ------------------------------------------------------------------
    # Password detection
    # ------------------------------------------------------------------

    @staticmethod
    def detect_password(archive: str) -> bool:
        """Return True if *archive* is a password-protected zip.

        Only works for zip archives; tar archives do not support encryption
        at the format level.
        """
        archive_path = Path(archive)
        if not archive_path.is_file():
            raise CommandError(f"Archive not found: {archive}")

        suffixes = archive_path.suffixes
        if not any(".zip" in s for s in suffixes):
            return False

        try:
            with zipfile.ZipFile(archive_path, "r") as zf:
                for info in zf.infolist():
                    if info.flag_bits & 0x1:
                        return True
        except zipfile.BadZipFile as exc:
            raise CommandError(f"Invalid zip archive: {exc}") from exc
        except OSError as exc:
            raise CommandError(f"Failed to read archive: {exc}") from exc

        return False

    # ------------------------------------------------------------------
    # Zip
    # ------------------------------------------------------------------

    @staticmethod
    def create_zip(
        source_paths: list[str],
        output: str,
        *,
        overwrite: bool = False,
        compress_level: int = 6,
        progress_callback: Callable[[str], None] | None = None,
    ) -> dict[str, Any]:
        """Create a zip archive from the given files and/or directories.

        Parameters
        ----------
        compress_level:
            Compression level 0-9 (0 = store only, 9 = max compression).
        """
        if not 0 <= compress_level <= 9:
            raise CommandError(f"compress_level must be 0-9, got {compress_level}")

        paths = ArchiveService._validate_sources(source_paths)
        out = ArchiveService._resolve_output(output, overwrite=overwrite)

        file_count = 0
        total_size = 0

        try:
            with zipfile.ZipFile(
                out, "w", zipfile.ZIP_DEFLATED, compresslevel=compress_level
            ) as zf:
                for base in paths:
                    if base.is_file():
                        zf.write(base, base.name)
                        file_count += 1
                        total_size += base.stat().st_size
                        if progress_callback:
                            progress_callback(base.name)
                    elif base.is_dir():
                        for child in sorted(base.rglob("*")):
                            if child.is_file():
                                arcname = str(child.relative_to(base.parent))
                                zf.write(child, arcname)
                                file_count += 1
                                total_size += child.stat().st_size
                                if progress_callback:
                                    progress_callback(arcname)
        except PermissionError as exc:
            raise CommandError(f"Permission denied: {exc}") from exc
        except OSError as exc:
            raise CommandError(f"Failed to create zip: {exc}") from exc

        archive_size = out.stat().st_size
        return {
            "archive": str(out),
            "file_count": file_count,
            "total_size_bytes": total_size,
            "archive_size_bytes": archive_size,
        }

    @staticmethod
    def extract_zip(
        archive: str,
        output_dir: str,
        *,
        overwrite: bool = False,
        progress_callback: Callable[[str], None] | None = None,
    ) -> dict[str, Any]:
        """Extract a zip archive to *output_dir*.

        Returns
        -------
        dict
            ``{"archive", "output_dir", "file_count", "total_size_bytes"}``
        """
        archive_path = Path(archive)
        if not archive_path.is_file():
            raise CommandError(f"Archive not found: {archive}")

        dest = Path(output_dir)
        if dest.exists() and any(dest.iterdir()) and not overwrite:
            raise CommandError(
                f"Output directory is not empty: {dest}. Use --overwrite to proceed."
            )
        dest.mkdir(parents=True, exist_ok=True)

        file_count = 0
        total_size = 0

        try:
            with zipfile.ZipFile(archive_path, "r") as zf:
                for info in zf.infolist():
                    if info.is_dir():
                        continue
                    zf.extract(info, dest)
                    extracted = dest / info.filename
                    file_count += 1
                    total_size += extracted.stat().st_size
                    if progress_callback:
                        progress_callback(info.filename)
        except PermissionError as exc:
            raise CommandError(f"Permission denied: {exc}") from exc
        except zipfile.BadZipFile as exc:
            raise CommandError(f"Invalid zip archive: {exc}") from exc
        except OSError as exc:
            raise CommandError(f"Failed to extract zip: {exc}") from exc

        return {
            "archive": str(archive_path),
            "output_dir": str(dest),
            "file_count": file_count,
            "total_size_bytes": total_size,
        }

    # ------------------------------------------------------------------
    # Tar
    # ------------------------------------------------------------------

    @staticmethod
    def create_tar(
        source_paths: list[str],
        output: str,
        *,
        compression: str = "gz",
        overwrite: bool = False,
        progress_callback: Callable[[str], None] | None = None,
    ) -> dict[str, Any]:
        """Create a tar archive with optional compression.

        Parameters
        ----------
        compression:
            One of ``"gz"``, ``"bz2"``, ``"xz"``, or ``""`` for uncompressed.
        """
        valid_compressions = {"gz", "bz2", "xz", ""}
        if compression not in valid_compressions:
            raise CommandError(
                f"Unsupported compression: {compression!r}. "
                f"Choose from: {', '.join(sorted(valid_compressions - {''}))}"
            )

        paths = ArchiveService._validate_sources(source_paths)
        out = ArchiveService._resolve_output(output, overwrite=overwrite)

        file_count, total_size = 0, 0
        mode = (
            "w:gz"
            if compression == "gz"
            else "w:bz2"
            if compression == "bz2"
            else "w:xz"
            if compression == "xz"
            else "w"
        )

        try:
            with tarfile.open(str(out), mode) as tf:  # type: ignore[call-overload]
                for base in paths:
                    if base.is_file():
                        tf.add(base, arcname=base.name)
                        file_count += 1
                        total_size += base.stat().st_size
                        if progress_callback:
                            progress_callback(base.name)
                    elif base.is_dir():
                        for child in sorted(base.rglob("*")):
                            if child.is_file():
                                arcname = str(child.relative_to(base.parent))
                                tf.add(child, arcname=arcname)
                                file_count += 1
                                total_size += child.stat().st_size
                                if progress_callback:
                                    progress_callback(arcname)
        except PermissionError as exc:
            raise CommandError(f"Permission denied: {exc}") from exc
        except OSError as exc:
            raise CommandError(f"Failed to create tar: {exc}") from exc

        archive_size = out.stat().st_size
        return {
            "archive": str(out),
            "file_count": file_count,
            "total_size_bytes": total_size,
            "archive_size_bytes": archive_size,
            "compression": compression or "none",
        }

    @staticmethod
    def extract_tar(
        archive: str,
        output_dir: str,
        *,
        progress_callback: Callable[[str], None] | None = None,
    ) -> dict[str, Any]:
        """Extract a tar archive to *output_dir*.

        Returns
        -------
        dict
            ``{"archive", "output_dir", "file_count", "total_size_bytes"}``
        """
        archive_path = Path(archive)
        if not archive_path.is_file():
            raise CommandError(f"Archive not found: {archive}")

        dest = Path(output_dir)
        dest.mkdir(parents=True, exist_ok=True)

        file_count = 0
        total_size = 0

        try:
            with tarfile.open(archive_path, "r:*") as tf:
                tf.extractall(dest, filter="data")
                for member in tf.getmembers():
                    if member.isfile():
                        file_count += 1
                        total_size += member.size
                        if progress_callback:
                            progress_callback(member.name)
        except PermissionError as exc:
            raise CommandError(f"Permission denied: {exc}") from exc
        except tarfile.TarError as exc:
            raise CommandError(f"Invalid tar archive: {exc}") from exc
        except OSError as exc:
            raise CommandError(f"Failed to extract tar: {exc}") from exc

        return {
            "archive": str(archive_path),
            "output_dir": str(dest),
            "file_count": file_count,
            "total_size_bytes": total_size,
        }

    # ------------------------------------------------------------------
    # Listing
    # ------------------------------------------------------------------

    @staticmethod
    def list_archive(archive: str) -> dict[str, Any]:
        """List contents of a zip or tar archive.

        Returns
        -------
        dict
            ``{"archive", "format", "file_count", "total_size_bytes",
              "entries": [{"name", "size", "compressed_size?"}]}``
        """
        archive_path = Path(archive)
        if not archive_path.is_file():
            raise CommandError(f"Archive not found: {archive}")

        suffix = archive_path.suffixes
        try:
            if any(".zip" in s for s in suffix):
                return ArchiveService._list_zip(archive_path)
            return ArchiveService._list_tar(archive_path)
        except zipfile.BadZipFile as exc:
            raise CommandError(f"Invalid zip archive: {exc}") from exc
        except tarfile.TarError as exc:
            raise CommandError(f"Invalid tar archive: {exc}") from exc
        except PermissionError as exc:
            raise CommandError(f"Permission denied: {exc}") from exc
        except OSError as exc:
            raise CommandError(f"Failed to read archive: {exc}") from exc

    @staticmethod
    def _list_zip(archive_path: Path) -> dict[str, Any]:
        entries: list[dict[str, Any]] = []
        total_size = 0

        with zipfile.ZipFile(archive_path, "r") as zf:
            for info in zf.infolist():
                entries.append(
                    {
                        "name": info.filename,
                        "size": info.file_size,
                        "compressed_size": info.compress_size,
                    }
                )
                total_size += info.file_size

        return {
            "archive": str(archive_path),
            "format": "zip",
            "file_count": len(entries),
            "total_size_bytes": total_size,
            "entries": entries,
        }

    @staticmethod
    def _list_tar(archive_path: Path) -> dict[str, Any]:
        entries: list[dict[str, Any]] = []
        total_size = 0

        with tarfile.open(archive_path, "r:*") as tf:
            for member in tf.getmembers():
                entries.append(
                    {
                        "name": member.name,
                        "size": member.size,
                    }
                )
                total_size += member.size

        return {
            "archive": str(archive_path),
            "format": "tar",
            "file_count": len(entries),
            "total_size_bytes": total_size,
            "entries": entries,
        }
