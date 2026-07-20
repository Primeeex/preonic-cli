"""Diff service — text, JSON, and directory comparisons."""

from __future__ import annotations

import difflib
import filecmp
import json
from pathlib import Path
from typing import Any

from preonic.exceptions import CommandError

__all__ = [
    "DiffService",
]


class DiffService:
    """Compare text, JSON data, and directories."""

    @staticmethod
    def text(
        text1: str,
        text2: str,
        context_lines: int = 3,
    ) -> dict[str, Any]:
        """Compute a line-by-line unified diff between two texts."""
        lines1 = text1.splitlines(keepends=True)
        lines2 = text2.splitlines(keepends=True)

        diff = list(
            difflib.unified_diff(
                lines1,
                lines2,
                fromfile="text1",
                tofile="text2",
                n=context_lines,
            )
        )

        additions = sum(1 for line in diff if line.startswith("+") and not line.startswith("+++"))
        deletions = sum(1 for line in diff if line.startswith("-") and not line.startswith("---"))

        return {
            "diff": "".join(diff),
            "additions": additions,
            "deletions": deletions,
            "total_changes": additions + deletions,
            "identical": len(diff) == 0,
        }

    @staticmethod
    def json(data1: Any, data2: Any) -> dict[str, Any]:
        """Compare two JSON-serializable data structures and return differences."""
        if isinstance(data1, str):
            data1 = json.loads(data1)
        if isinstance(data2, str):
            data2 = json.loads(data2)

        return DiffService._compare(data1, data2, path="")

    @staticmethod
    def _compare(a: Any, b: Any, *, path: str) -> dict[str, Any]:
        changed: dict[str, Any] = {}
        added: dict[str, Any] = {}
        removed: dict[str, Any] = {}

        if a == b:
            return {"changed": changed, "added": added, "removed": removed, "identical": True}

        if type(a) is not type(b):
            changed[path or "(root)"] = {"from": a, "to": b}
            return {"changed": changed, "added": added, "removed": removed, "identical": False}

        if isinstance(a, dict):
            all_keys = set(a) | set(b)
            for key in sorted(all_keys):
                key_path = f"{path}.{key}" if path else key
                if key not in a:
                    added[key_path] = b[key]
                elif key not in b:
                    removed[key_path] = a[key]
                else:
                    sub = DiffService._compare(a[key], b[key], path=key_path)
                    changed.update(sub["changed"])
                    added.update(sub["added"])
                    removed.update(sub["removed"])
        elif isinstance(a, list):
            max_len = max(len(a), len(b))
            for i in range(max_len):
                item_path = f"{path}[{i}]"
                if i >= len(a):
                    added[item_path] = b[i]
                elif i >= len(b):
                    removed[item_path] = a[i]
                else:
                    sub = DiffService._compare(a[i], b[i], path=item_path)
                    changed.update(sub["changed"])
                    added.update(sub["added"])
                    removed.update(sub["removed"])
        else:
            changed[path or "(root)"] = {"from": a, "to": b}

        identical = not changed and not added and not removed
        return {"changed": changed, "added": added, "removed": removed, "identical": identical}

    @staticmethod
    def directory(dir1: str | Path, dir2: str | Path) -> dict[str, Any]:
        """Recursively compare two directories."""
        p1 = Path(dir1)
        p2 = Path(dir2)

        if not p1.exists():
            raise CommandError(f"Directory not found: {dir1}")
        if not p2.exists():
            raise CommandError(f"Directory not found: {dir2}")
        if not p1.is_dir():
            raise CommandError(f"Not a directory: {dir1}")
        if not p2.is_dir():
            raise CommandError(f"Not a directory: {dir2}")

        dcmp = filecmp.dircmp(str(p1), str(p2))

        result: dict[str, Any] = {
            "dir1": str(p1),
            "dir2": str(p2),
            "only_in_dir1": sorted(dcmp.left_only),
            "only_in_dir2": sorted(dcmp.right_only),
            "common_files": sorted(dcmp.common_files),
            "common_dirs": sorted(dcmp.common_dirs),
            "different_files": sorted(dcmp.diff_files),
        }

        subdirs: dict[str, Any] = {}
        for subdir in dcmp.common_dirs:
            sub1 = p1 / subdir
            sub2 = p2 / subdir
            sub_result = DiffService._compare_dirs_recursive(sub1, sub2)
            subdirs[subdir] = sub_result

        result["subdirectories"] = subdirs
        result["identical"] = (
            not result["only_in_dir1"]
            and not result["only_in_dir2"]
            and not result["different_files"]
            and all(v.get("identical", False) for v in subdirs.values())
        )
        return result

    @staticmethod
    def _compare_dirs_recursive(p1: Path, p2: Path) -> dict[str, Any]:
        dcmp = filecmp.dircmp(str(p1), str(p2))
        subdirs: dict[str, Any] = {}
        for subdir in dcmp.common_dirs:
            subdirs[subdir] = DiffService._compare_dirs_recursive(p1 / subdir, p2 / subdir)

        identical = (
            not dcmp.left_only
            and not dcmp.right_only
            and not dcmp.diff_files
            and all(v.get("identical", False) for v in subdirs.values())
        )
        return {
            "only_in_dir1": sorted(dcmp.left_only),
            "only_in_dir2": sorted(dcmp.right_only),
            "different_files": sorted(dcmp.diff_files),
            "subdirectories": subdirs,
            "identical": identical,
        }
