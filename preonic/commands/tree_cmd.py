"""Filesystem tree display command."""

from __future__ import annotations

import fnmatch
import json as json_mod
import os
import stat
from pathlib import Path
from typing import Annotated, Any

import typer

from preonic.core.context import get_context
from preonic.formatters.output import console, print_error

app = typer.Typer(invoke_without_command=True, help="Display directory tree structure.")

_DEFAULT_SKIPS = {
    ".git",
    "__pycache__",
    ".DS_Store",
    ".pytest_cache",
    "node_modules",
    ".mypy_cache",
}


def _read_gitignore_patterns(directory: Path) -> list[str]:
    """Parse .gitignore files from *directory* upward, returning glob patterns."""
    patterns: list[str] = []
    search = directory.resolve()
    seen: set[Path] = set()
    while True:
        if search in seen:
            break
        seen.add(search)
        gi = search / ".gitignore"
        if gi.is_file():
            try:
                for line in gi.read_text(encoding="utf-8", errors="replace").splitlines():
                    line = line.strip()
                    if line and not line.startswith("#"):
                        patterns.append(line)
            except OSError:
                pass
        parent = search.parent
        if parent == search:
            break
        search = parent
    return patterns


def _matches_gitignore(rel: str, patterns: list[str]) -> bool:
    """Return True if *rel* (relative POSIX path) matches any gitignore pattern."""
    name = Path(rel).name
    return any(fnmatch.fnmatch(rel, pat) or fnmatch.fnmatch(name, pat) for pat in patterns)


def _human_size(nbytes: float) -> str:
    """Format *nbytes* as a human-readable size string."""
    for unit in ("B", "KiB", "MiB", "GiB", "TiB"):
        if abs(nbytes) < 1024:
            return f"{nbytes:.1f} {unit}"
        nbytes /= 1024
    return f"{nbytes:.1f} PiB"


def _format_permissions(mode: int) -> str:
    """Format an integer st_mode value into a POSIX permission string."""
    return stat.filemode(mode)


def _batch_stat(paths: list[Path]) -> dict[Path, os.stat_result]:
    """Stat many paths in one pass, skipping failures."""
    results: dict[Path, os.stat_result] = {}
    for p in paths:
        try:
            results[p] = p.stat()
        except OSError:
            continue
    return results


class _TreeBuilder:
    """Walk a directory tree and produce a nested dict + Rich tree widget."""

    def __init__(
        self,
        *,
        max_depth: int,
        dirs_only: bool,
        files_only: bool,
        show_hidden: bool,
        respect_gitignore: bool,
        show_permissions: bool,
        show_sizes: bool,
        sort_key: str,
        follow_symlinks: bool = False,
    ) -> None:
        self.max_depth = max_depth
        self.dirs_only = dirs_only
        self.files_only = files_only
        self.show_hidden = show_hidden
        self.respect_gitignore = respect_gitignore
        self.show_permissions = show_permissions
        self.show_sizes = show_sizes
        self.sort_key = sort_key
        self.follow_symlinks = follow_symlinks
        self.dir_count = 0
        self.file_count = 0
        self.total_size = 0
        self._visited: set[int] = set()

    # -- sorting helpers ------------------------------------------------

    def _sort_entries(
        self,
        entries: list[tuple[str, Path]],
        *,
        stat_cache: dict[Path, os.stat_result] | None = None,
    ) -> list[tuple[str, Path]]:
        """Sort a list of (name, path) tuples according to *self.sort_key*."""
        if self.sort_key == "name":
            return sorted(entries, key=lambda t: t[0].lower())
        if self.sort_key == "size":
            cache = stat_cache or {}
            return sorted(entries, key=lambda t: cache.get(t[1], t[1].stat()).st_size, reverse=True)
        if self.sort_key == "date":
            cache = stat_cache or {}
            return sorted(
                entries,
                key=lambda t: cache.get(t[1], t[1].stat()).st_mtime,
                reverse=True,
            )
        return sorted(entries, key=lambda t: t[0].lower())

    # -- public API --------------------------------------------------------

    def build(self, root: Path) -> dict[str, Any]:
        """Walk *root* and return a nested dict representation."""
        self.dir_count = 0
        self.file_count = 0
        self.total_size = 0
        self._visited.clear()
        resolved = root.resolve()
        self._visited.add(resolved.stat().st_ino if resolved.exists() else -1)
        node = self._scan(root, depth=0, prefix_patterns=[])
        return node

    def build_rich_tree(self, root: Path) -> Any:
        """Walk *root* and return a Rich :class:`Tree` widget."""
        from rich.tree import Tree as RichTree

        self.dir_count = 0
        self.file_count = 0
        self.total_size = 0
        self._visited.clear()
        resolved = root.resolve()
        self._visited.add(resolved.stat().st_ino if resolved.exists() else -1)
        rich_tree = RichTree(f"[bold blue]{root.name}[/]", guide_style="bright_black")
        self._scan_rich(root, rich_tree, depth=0, prefix_patterns=[])
        return rich_tree

    # -- internals ---------------------------------------------------------

    def _should_skip(self, name: str, parent_patterns: list[str], full_rel: str) -> bool:
        if not self.show_hidden and name.startswith("."):
            return True
        if name in _DEFAULT_SKIPS:
            return True
        return self.respect_gitignore and _matches_gitignore(full_rel, parent_patterns)

    def _scan(
        self,
        directory: Path,
        *,
        depth: int,
        prefix_patterns: list[str],
    ) -> dict[str, Any]:
        """Recursively scan *directory* and return a node dict."""
        node: dict[str, Any] = {
            "name": directory.name or str(directory),
            "type": "directory",
            "children": [],
        }

        if self.max_depth and depth >= self.max_depth:
            return node

        patterns = list(prefix_patterns)
        if self.respect_gitignore:
            patterns.extend(_read_gitignore_patterns(directory))

        entries = _safe_scandir(directory)
        dirs: list[tuple[str, Path]] = []
        files: list[tuple[str, Path, os.stat_result]] = []

        for entry_name, entry_path in entries:
            rel = str((directory / entry_name).relative_to(directory))
            if self._should_skip(entry_name, patterns, rel):
                continue

            try:
                is_symlink = entry_path.is_symlink()
                if is_symlink:
                    real = entry_path.resolve()
                    if not real.exists():
                        continue
                    is_dir = real.is_dir()
                    stat_result = real.stat()
                else:
                    is_dir = entry_path.is_dir()
                    stat_result = entry_path.stat()
            except OSError:
                continue

            # cycle protection
            if is_dir:
                ino = stat_result.st_ino
                if ino in self._visited:
                    continue
                self._visited.add(ino)

            if is_dir:
                dirs.append((entry_name, entry_path))
            else:
                files.append((entry_name, entry_path, stat_result))

        dirs = self._sort_entries(dirs)
        files.sort(key=lambda t: t[0].lower())

        if not self.files_only:
            for _name, path in dirs:
                self.dir_count += 1
                child = self._scan(path, depth=depth + 1, prefix_patterns=patterns)
                node["children"].append(child)

        if not self.dirs_only:
            for name, path, st in files:
                self.file_count += 1
                self.total_size += st.st_size
                is_link = path.is_symlink()
                file_node: dict[str, Any] = {
                    "name": name,
                    "type": "symlink" if is_link else "file",
                    "size": st.st_size,
                }
                if self.show_permissions:
                    file_node["permissions"] = _format_permissions(st.st_mode)
                if is_link:
                    try:
                        file_node["target"] = str(path.resolve())
                    except OSError:
                        file_node["target"] = ""
                node["children"].append(file_node)

        return node

    def _scan_rich(
        self,
        directory: Path,
        rich_tree: Any,
        *,
        depth: int,
        prefix_patterns: list[str],
    ) -> None:
        """Recursively scan *directory* and populate *rich_tree*."""
        if self.max_depth and depth >= self.max_depth:
            return

        patterns = list(prefix_patterns)
        if self.respect_gitignore:
            patterns.extend(_read_gitignore_patterns(directory))

        entries = _safe_scandir(directory)
        dirs: list[tuple[str, Path]] = []
        files: list[tuple[str, Path, os.stat_result]] = []

        for entry_name, entry_path in entries:
            rel = str((directory / entry_name).relative_to(directory))
            if self._should_skip(entry_name, patterns, rel):
                continue

            try:
                is_symlink = entry_path.is_symlink()
                if is_symlink:
                    real = entry_path.resolve()
                    if not real.exists():
                        continue
                    is_dir = real.is_dir()
                    stat_result = real.stat()
                else:
                    is_dir = entry_path.is_dir()
                    stat_result = entry_path.stat()
            except OSError:
                continue

            if is_dir:
                ino = stat_result.st_ino
                if ino in self._visited:
                    continue
                self._visited.add(ino)

            if is_dir:
                dirs.append((entry_name, entry_path))
            else:
                files.append((entry_name, entry_path, stat_result))

        dirs = self._sort_entries(dirs)
        files.sort(key=lambda t: t[0].lower())

        from rich.text import Text

        if not self.files_only:
            for name, path in dirs:
                self.dir_count += 1
                label = Text(name, style="bold blue")
                subtree = rich_tree.add(label)
                self._scan_rich(path, subtree, depth=depth + 1, prefix_patterns=patterns)

        if not self.dirs_only:
            for name, path, st in files:
                self.file_count += 1
                self.total_size += st.st_size
                is_link = path.is_symlink()
                parts: list[tuple[str, str]] = []

                if self.show_permissions:
                    perms = _format_permissions(st.st_mode)
                    parts.append((f"{perms} ", "dim"))

                parts.append((name, "bold cyan" if is_link else "bold white"))

                if is_link:
                    try:
                        target = str(path.resolve())
                    except OSError:
                        target = "?"
                    parts.append((" -> ", "dim"))
                    parts.append((target, "magenta"))

                if self.show_sizes:
                    size_str = _human_size(st.st_size)
                    parts.append((f"  [{size_str}]", "dim"))

                label = Text.assemble(*parts)
                rich_tree.add(label)


def _safe_scandir(directory: Path) -> list[tuple[str, Path]]:
    """Wrapper around os.scandir that handles permission errors."""
    try:
        with os.scandir(directory) as it:
            return [(e.name, Path(e.path)) for e in it]
    except PermissionError:
        return []
    except OSError:
        return []


def _collect_stats(node: dict[str, Any]) -> tuple[int, int, int]:
    """Return (dir_count, file_count, total_size) from a tree node."""
    dirs = 0
    files = 0
    size = 0
    for child in node.get("children", []):
        if child.get("type") == "directory":
            dirs += 1
            d, f, s = _collect_stats(child)
            dirs += d
            files += f
            size += s
        else:
            files += 1
            size += child.get("size", 0)
    return dirs, files, size


@app.callback(invoke_without_command=True)
def tree_cmd(
    ctx: typer.Context,
    path: Annotated[str, typer.Argument(help="Directory to display.")] = ".",
    depth: Annotated[int, typer.Option("--depth", "-d", help="Max depth (0 = unlimited).")] = 3,
    dirs_only: Annotated[bool, typer.Option("--dirs-only", help="Show only directories.")] = False,
    files_only: Annotated[bool, typer.Option("--files-only", help="Show only files.")] = False,
    show_hidden: Annotated[
        bool, typer.Option("--show-hidden", "-a", help="Include hidden files.")
    ] = False,
    respect_gitignore: Annotated[
        bool, typer.Option("--gitignore", help="Respect .gitignore rules.")
    ] = True,
    show_permissions: Annotated[
        bool, typer.Option("--permissions", "-p", help="Show file permissions.")
    ] = False,
    show_sizes: Annotated[bool, typer.Option("--sizes", "-s", help="Show file sizes.")] = False,
    sort_by: Annotated[
        str, typer.Option("--sort", help="Sort entries: name, size, or date.")
    ] = "name",
    json_output: Annotated[bool, typer.Option("--json", "-j", help="Output as JSON.")] = False,
) -> None:
    """Display directory tree structure."""
    obj = get_context(ctx)
    target = Path(path).resolve()

    if not target.exists():
        print_error(f"Path does not exist: {path}")
        raise typer.Exit(code=1)

    if not target.is_dir():
        print_error(f"Not a directory: {path}")
        raise typer.Exit(code=1)

    use_json = json_output or obj.json_mode

    if sort_by not in ("name", "size", "date"):
        print_error(f"Invalid sort key: {sort_by!r}. Choose from: name, size, date")
        raise typer.Exit(code=1)

    builder = _TreeBuilder(
        max_depth=depth,
        dirs_only=dirs_only,
        files_only=files_only,
        show_hidden=show_hidden,
        respect_gitignore=respect_gitignore,
        show_permissions=show_permissions,
        show_sizes=show_sizes,
        sort_key=sort_by,
    )

    if use_json:
        tree_node = builder.build(target)
        dirs, files, size = _collect_stats(tree_node)
        result = {
            "path": str(target),
            "tree": tree_node,
            "stats": {"dirs": dirs, "files": files, "total_size": size},
        }
        console.print(json_mod.dumps(result, indent=2, default=str))
    else:
        rich_tree = builder.build_rich_tree(target)
        console.print(rich_tree)

        dirs_str = _human_size(builder.total_size)
        console.print()
        console.print(
            f"[dim]{builder.dir_count} director{'y' if builder.dir_count == 1 else 'ies'}, "
            f"{builder.file_count} file{'s' if builder.file_count != 1 else ''}, "
            f"{dirs_str}[/]"
        )
