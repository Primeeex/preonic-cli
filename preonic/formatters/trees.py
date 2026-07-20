"""Rich tree builder utilities."""

from __future__ import annotations

from typing import TYPE_CHECKING

from rich.tree import Tree

if TYPE_CHECKING:
    from pathlib import Path

__all__ = [
    "build_file_tree",
]


def build_file_tree(
    root: Path,
    *,
    files: list[Path] | None = None,
    max_depth: int | None = None,
    show_size: bool = False,
) -> Tree:
    """Build a Rich :class:`Tree` from a directory structure.

    Parameters
    ----------
    root:
        The root directory to display.
    files:
        If provided, only these files are included. Otherwise all children of *root*
        up to *max_depth* are shown.
    max_depth:
        Maximum recursion depth. ``None`` means unlimited.
    show_size:
        When ``True``, append file sizes in parentheses.
    """
    label = root.name or str(root)
    tree = Tree(f"[bold]{label}[/]", guide_style="dim")

    if files is not None:
        _add_files(tree, root, files, show_size=show_size)
    else:
        _add_directory(tree, root, depth=0, max_depth=max_depth, show_size=show_size)

    return tree


def _add_files(tree: Tree, root: Path, files: list[Path], *, show_size: bool) -> None:
    for path in sorted(files):
        rel = path.relative_to(root)
        parts = rel.parts
        current = tree
        for part in parts[:-1]:
            children = {str(c.label): c for c in current.children}
            if part in children:
                current = children[part]
            else:
                child = current.add(f"[bold blue]{part}[/]")
                current = child
        name = parts[-1]
        if show_size and path.is_file():
            size = path.stat().st_size
            from preonic.utils.formatting import format_bytes

            name = f"{name} [dim]({format_bytes(size)})[/]"
        current.add(name)


def _add_directory(
    tree: Tree,
    path: Path,
    *,
    depth: int,
    max_depth: int | None,
    show_size: bool,
) -> None:
    if max_depth is not None and depth >= max_depth:
        return
    entries = sorted(path.iterdir(), key=lambda p: (not p.is_dir(), p.name.lower()))
    for entry in entries:
        if entry.name.startswith("."):
            continue
        if entry.is_dir():
            child = tree.add(f"[bold blue]{entry.name}[/]")
            _add_directory(child, entry, depth=depth + 1, max_depth=max_depth, show_size=show_size)
        else:
            label = entry.name
            if show_size:
                from preonic.utils.formatting import format_bytes

                label = f"{label} [dim]({format_bytes(entry.stat().st_size)})[/]"
            tree.add(label)
