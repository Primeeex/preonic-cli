"""Tests for formatters (panels, trees, render)."""

from __future__ import annotations

from typing import TYPE_CHECKING

from rich.panel import Panel
from rich.tree import Tree

from preonic.formatters.panels import (
    build_info_panel,
    build_key_value_panel,
    build_panel,
    build_status_panel,
)
from preonic.formatters.render import render_json, render_records, render_table
from preonic.formatters.trees import build_file_tree

if TYPE_CHECKING:
    from pathlib import Path


class TestPanels:
    def test_build_panel(self) -> None:
        p = build_panel("hello", title="Test")
        assert isinstance(p, Panel)

    def test_build_key_value_panel(self) -> None:
        p = build_key_value_panel({"key": "value"}, title="KV")
        assert isinstance(p, Panel)

    def test_build_info_panel(self) -> None:
        p = build_info_panel("Info", {"status": "ok"})
        assert isinstance(p, Panel)

    def test_build_status_panel(self) -> None:
        p = build_status_panel("OK", "All good")
        assert isinstance(p, Panel)


class TestTrees:
    def test_file_tree(self, sample_files: dict[str, Path]) -> None:
        root = sample_files["hello.txt"].parent
        tree = build_file_tree(root)
        assert isinstance(tree, Tree)

    def test_file_tree_with_files(self, sample_files: dict[str, Path]) -> None:
        root = sample_files["hello.txt"].parent
        files = [sample_files["hello.txt"], sample_files["data.json"]]
        tree = build_file_tree(root, files=files)
        assert isinstance(tree, Tree)


class TestRender:
    def test_render_json(self, capsys: object) -> None:
        render_json({"key": "value"})

    def test_render_table(self, capsys: object) -> None:
        render_table(["Name", "Value"], [["a", "1"], ["b", "2"]])

    def test_render_records(self, capsys: object) -> None:
        render_records([{"name": "a", "val": 1}, {"name": "b", "val": 2}])

    def test_render_records_empty(self, capsys: object) -> None:
        render_records([])
