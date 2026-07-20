"""Security audit and file permission analysis service."""

from __future__ import annotations

import stat
from pathlib import Path  # noqa: TC003
from typing import Any

from preonic.exceptions import CommandError

__all__ = [
    "AuditService",
]


class AuditService:
    """Analyze file permissions, detect security risks, and audit configurations."""

    @staticmethod
    def file_permissions(path: Path) -> dict[str, Any]:
        if not path.exists():
            raise CommandError(f"Path not found: {path}")

        st = path.stat()
        mode = st.st_mode
        perm_str = stat.filemode(mode)

        owner_name = ""
        group_name = ""
        try:
            import pwd

            owner_name = pwd.getpwuid(st.st_uid).pw_name
        except (ImportError, KeyError):
            owner_name = str(st.st_uid)
        try:
            import grp

            group_name = grp.getgrgid(st.st_gid).gr_name
        except (ImportError, KeyError):
            group_name = str(st.st_gid)

        is_world_writable = bool(mode & stat.S_IWOTH)
        is_world_readable = bool(mode & stat.S_IROTH)
        is_world_executable = bool(mode & stat.S_IXOTH)
        is_setuid = bool(mode & stat.S_ISUID)
        is_setgid = bool(mode & stat.S_ISGID)
        is_sticky = bool(mode & stat.S_ISVTX)

        risks: list[str] = []
        if is_world_writable:
            risks.append("World-writable — anyone can modify.")
        if is_setuid:
            risks.append("SUID bit set — runs as owner.")
        if is_setgid:
            risks.append("SGID bit set — runs as group.")
        if path.is_dir() and is_world_writable and not is_sticky:
            risks.append("World-writable directory without sticky bit.")

        return {
            "path": str(path),
            "type": "directory" if path.is_dir() else "file",
            "owner": owner_name,
            "group": group_name,
            "mode": perm_str,
            "octal": oct(mode & 0o7777),
            "size_bytes": st.st_size,
            "is_world_writable": is_world_writable,
            "is_world_readable": is_world_readable,
            "is_world_executable": is_world_executable,
            "is_setuid": is_setuid,
            "is_setgid": is_setgid,
            "risks": risks,
        }

    @staticmethod
    def scan_dangerous_permissions(
        paths: list[Path],
        *,
        recursive: bool = False,
        check_world_writable: bool = True,
        check_suid: bool = True,
        check_sgid: bool = True,
    ) -> list[dict[str, Any]]:
        results: list[dict[str, Any]] = []
        for base_path in paths:
            if not base_path.exists():
                continue

            targets: list[Path] = []
            if base_path.is_dir() and recursive:
                targets.extend(base_path.rglob("*"))
            else:
                targets.append(base_path)

            for p in targets:
                try:
                    info = AuditService.file_permissions(p)
                    risks = info.get("risks", [])
                    if not risks:
                        continue
                    if not check_world_writable:
                        risks = [r for r in risks if "World-writable" not in r]
                    if not check_suid:
                        risks = [r for r in risks if "SUID" not in r]
                    if not check_sgid:
                        risks = [r for r in risks if "SGID" not in r]
                    if risks:
                        results.append(
                            {
                                "path": str(p),
                                "severity": "high" if info.get("is_world_writable") else "medium",
                                "risks": risks,
                                "mode": info["mode"],
                            }
                        )
                except (PermissionError, OSError):
                    continue

        return results

    @staticmethod
    def check_exposed_secrets(path: Path) -> list[dict[str, Any]]:
        if not path.is_dir():
            return []

        secret_patterns = [
            "PRIVATE KEY",
            "-----BEGIN",
            "AKIA",  # AWS access key
            "sk-",  # OpenAI key prefix
            "ghp_",  # GitHub PAT
            "gho_",
            "ghu_",
            "ghs_",
            "ghr_",
        ]

        results: list[dict[str, Any]] = []
        for p in path.rglob("*"):
            if not p.is_file() or p.stat().st_size > 1048576:
                continue
            try:
                content = p.read_text(encoding="utf-8", errors="ignore")
                for pattern in secret_patterns:
                    if pattern in content:
                        results.append(
                            {
                                "path": str(p),
                                "pattern": pattern,
                                "severity": "critical",
                                "recommendation": f"File contains '{pattern}'. Remove or secure this file.",
                            }
                        )
                        break
            except (OSError, PermissionError):
                continue

        return results
