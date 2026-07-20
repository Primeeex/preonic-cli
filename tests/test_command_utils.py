"""Tests for command utilities."""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest
import typer

from preonic.utils.commands import (
    ensure_path,
    normalize_path,
    overwrite_prompt,
)

if TYPE_CHECKING:
    from pathlib import Path


class TestEnsurePath:
    def test_existing_path(self, tmp_path: Path) -> None:
        f = tmp_path / "a.txt"
        f.write_text("x")
        assert ensure_path(f) == f

    def test_missing_path_raises(self, tmp_path: Path) -> None:
        with pytest.raises(typer.BadParameter):
            ensure_path(tmp_path / "nope.txt")


class TestNormalizePath:
    def test_absolute(self) -> None:
        assert normalize_path("/tmp/test").is_absolute()

    def test_relative_to_base(self, tmp_path: Path) -> None:
        result = normalize_path("file.txt", base=tmp_path)
        assert result == tmp_path / "file.txt"

    def test_expands_user(self) -> None:
        result = normalize_path("~/test")
        assert "~" not in str(result)


class TestOverwritePrompt:
    def test_nonexistent_file(self, tmp_path: Path) -> None:
        assert overwrite_prompt(tmp_path / "new.txt") is True

    def test_force(self, tmp_path: Path) -> None:
        f = tmp_path / "existing.txt"
        f.write_text("x")
        assert overwrite_prompt(f, force=True) is True
