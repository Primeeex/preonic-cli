"""Backup service — create, restore, verify, and manage compressed backups."""

from __future__ import annotations

import hashlib
import json
import secrets
import tarfile
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from preonic.exceptions import CommandError

__all__ = [
    "BackupService",
]

_DEFAULT_EXCLUDES: list[str] = [".git", "node_modules", "__pycache__", ".DS_Store"]

_BACKUP_DIR = Path.home() / ".config" / "preonic"
_BACKUP_INDEX = _BACKUP_DIR / "backups.json"


class BackupService:
    """Create, restore, verify, and manage compressed tar.gz backups."""

    # ------------------------------------------------------------------
    # internal helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _load_index() -> list[dict[str, Any]]:
        if not _BACKUP_INDEX.exists():
            return []
        try:
            data = json.loads(_BACKUP_INDEX.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError) as exc:
            raise CommandError(f"Failed to read backup index: {exc}") from exc
        if isinstance(data, list):
            return data
        return []

    @staticmethod
    def _save_index(entries: list[dict[str, Any]]) -> None:
        _BACKUP_DIR.mkdir(parents=True, exist_ok=True)
        try:
            _BACKUP_INDEX.write_text(json.dumps(entries, indent=2, default=str), encoding="utf-8")
        except OSError as exc:
            raise CommandError(f"Failed to write backup index: {exc}") from exc

    @staticmethod
    def _sha256(path: Path) -> str:
        h = hashlib.sha256()
        with open(path, "rb") as fh:
            for chunk in iter(lambda: fh.read(65536), b""):
                h.update(chunk)
        return h.hexdigest()

    @staticmethod
    def _count_files(path: Path) -> int:
        count = 0
        try:
            with tarfile.open(path, "r:*") as tf:
                for member in tf.getmembers():
                    if member.isfile():
                        count += 1
        except tarfile.TarError as exc:
            raise CommandError(f"Cannot read archive: {exc}") from exc
        return count

    @staticmethod
    def _find_entry(entries: list[dict[str, Any]], backup_id: str) -> dict[str, Any]:
        for entry in entries:
            if entry.get("id") == backup_id:
                return entry
        raise CommandError(f"Backup not found: {backup_id}")

    # ------------------------------------------------------------------
    # public API
    # ------------------------------------------------------------------

    @classmethod
    def create(
        cls,
        source: str,
        output: str | None = None,
        *,
        exclude: list[str] | None = None,
        name: str = "",
    ) -> dict[str, Any]:
        """Create a compressed tar.gz backup of *source*.

        Parameters
        ----------
        source:
            File or directory path to back up.
        output:
            Destination path for the archive.  When *None* a path is
            generated automatically under ``~/.config/preonic/backups/``.
        exclude:
            Glob patterns to exclude.  Defaults to ``_DEFAULT_EXCLUDES``.
        name:
            Human-readable label stored in metadata.

        Returns
        -------
        dict
            Metadata for the created backup.
        """
        src = Path(source)
        if not src.exists():
            raise CommandError(f"Source path not found: {source}")

        patterns = exclude if exclude is not None else list(_DEFAULT_EXCLUDES)

        backup_id = secrets.token_hex(8)
        ts = datetime.now(UTC).strftime("%Y%m%d_%H%M%S")
        safe_name = name.replace(" ", "_") if name else src.name

        if output is not None:
            out = Path(output)
        else:
            backup_dir = _BACKUP_DIR / "backups"
            backup_dir.mkdir(parents=True, exist_ok=True)
            out = backup_dir / f"{safe_name}_{ts}_{backup_id[:8]}.tar.gz"

        out.parent.mkdir(parents=True, exist_ok=True)
        if out.exists():
            raise CommandError(f"Output file already exists: {out}")

        file_count = 0
        try:
            with tarfile.open(out, "w:gz") as tf:
                if src.is_file():
                    tf.add(src, arcname=src.name)
                    file_count = 1
                elif src.is_dir():
                    for child in sorted(src.rglob("*")):
                        if not child.is_file():
                            continue
                        skip = False
                        for pattern in patterns:
                            if pattern in str(child):
                                skip = True
                                break
                        if skip:
                            continue
                        arcname = str(child.relative_to(src.parent))
                        tf.add(child, arcname=arcname)
                        file_count += 1
                else:
                    raise CommandError(f"Unsupported source type: {src}")
        except (PermissionError, OSError) as exc:
            if out.exists():
                out.unlink(missing_ok=True)
            raise CommandError(f"Failed to create backup: {exc}") from exc

        size = out.stat().st_size
        checksum = cls._sha256(out)
        created_at = datetime.now(UTC).isoformat()

        entry: dict[str, Any] = {
            "id": backup_id,
            "name": name or safe_name,
            "source": str(src.resolve()),
            "path": str(out.resolve()),
            "size": size,
            "created_at": created_at,
            "checksum": checksum,
            "file_count": file_count,
        }

        entries = cls._load_index()
        entries.append(entry)
        cls._save_index(entries)

        return entry

    @classmethod
    def restore(
        cls,
        backup_id: str,
        dest: str,
        *,
        overwrite: bool = False,
    ) -> dict[str, Any]:
        """Restore a backup to *dest*.

        Parameters
        ----------
        backup_id:
            The unique backup identifier.
        dest:
            Destination directory.
        overwrite:
            When *True*, overwrite existing files silently.

        Returns
        -------
        dict
            Summary of the restore operation.
        """
        entries = cls._load_index()
        entry = cls._find_entry(entries, backup_id)

        archive_path = Path(entry["path"])
        if not archive_path.is_file():
            raise CommandError(f"Backup archive missing: {archive_path}")

        destination = Path(dest)
        if destination.exists() and any(destination.iterdir()) and not overwrite:
            raise CommandError(
                f"Destination is not empty: {destination}. Use --overwrite to proceed."
            )
        destination.mkdir(parents=True, exist_ok=True)

        file_count = 0
        try:
            with tarfile.open(archive_path, "r:*") as tf:
                tf.extractall(destination, filter="data")
                for member in tf.getmembers():
                    if member.isfile():
                        file_count += 1
        except (PermissionError, tarfile.TarError, OSError) as exc:
            raise CommandError(f"Failed to restore backup: {exc}") from exc

        return {
            "id": backup_id,
            "name": entry["name"],
            "destination": str(destination.resolve()),
            "file_count": file_count,
            "restored_at": datetime.now(UTC).isoformat(),
        }

    @classmethod
    def list_backups(cls) -> list[dict[str, Any]]:
        """Return metadata for every known backup."""
        return cls._load_index()

    @classmethod
    def verify(cls, backup_id: str) -> dict[str, Any]:
        """Verify the checksum integrity of a backup.

        Returns
        -------
        dict
            ``{"id", "checksum", "current_checksum", "valid"}``
        """
        entries = cls._load_index()
        entry = cls._find_entry(entries, backup_id)

        archive_path = Path(entry["path"])
        if not archive_path.is_file():
            raise CommandError(f"Backup archive missing: {archive_path}")

        current = cls._sha256(archive_path)
        valid = current == entry["checksum"]

        return {
            "id": backup_id,
            "checksum": entry["checksum"],
            "current_checksum": current,
            "valid": valid,
        }

    @classmethod
    def delete(cls, backup_id: str) -> dict[str, Any]:
        """Delete a backup archive and its metadata entry.

        Returns
        -------
        dict
            ``{"id", "deleted_path", "deleted_at"}``
        """
        entries = cls._load_index()
        entry = cls._find_entry(entries, backup_id)

        archive_path = Path(entry["path"])
        if archive_path.is_file():
            try:
                archive_path.unlink()
            except OSError as exc:
                raise CommandError(f"Failed to delete archive: {exc}") from exc

        remaining = [e for e in entries if e.get("id") != backup_id]
        cls._save_index(remaining)

        return {
            "id": backup_id,
            "deleted_path": str(archive_path),
            "deleted_at": datetime.now(UTC).isoformat(),
        }
