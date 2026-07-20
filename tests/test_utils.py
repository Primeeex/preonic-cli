"""Tests for utility modules."""

from __future__ import annotations

import sys
from pathlib import Path

from preonic.utils.paths import ensure_dir, get_cache_dir, get_config_dir, get_data_dir, get_log_dir
from preonic.utils.system import get_platform_info, get_terminal_size, is_terminal


class TestPaths:
    """Tests for cross-platform path resolution."""

    def test_config_dir_returns_path(self) -> None:
        result = get_config_dir()
        assert isinstance(result, Path)
        assert "preonic" in result.name

    def test_data_dir_returns_path(self) -> None:
        result = get_data_dir()
        assert isinstance(result, Path)
        assert "preonic" in result.name

    def test_cache_dir_returns_path(self) -> None:
        result = get_cache_dir()
        assert isinstance(result, Path)
        assert "preonic" in result.name

    def test_log_dir_returns_path(self) -> None:
        result = get_log_dir()
        assert isinstance(result, Path)
        assert "preonic" in result.name

    def test_dirs_are_different(self) -> None:
        dirs = {get_config_dir(), get_data_dir(), get_cache_dir(), get_log_dir()}
        if sys.platform == "win32":
            assert len(dirs) >= 1
        elif sys.platform == "darwin":
            assert len(dirs) >= 2
        else:
            assert len(dirs) == 4

    def test_ensure_dir_creates_directory(self, tmp_path: Path) -> None:
        target = tmp_path / "a" / "b" / "c"
        result = ensure_dir(target)
        assert result.exists()
        assert result.is_dir()

    def test_ensure_dir_idempotent(self, tmp_path: Path) -> None:
        target = tmp_path / "existing"
        target.mkdir()
        result = ensure_dir(target)
        assert result.exists()


class TestSystem:
    """Tests for system detection utilities."""

    def test_platform_info_keys(self) -> None:
        info = get_platform_info()
        expected_keys = {
            "system",
            "release",
            "version",
            "machine",
            "python_version",
            "python_implementation",
        }
        assert set(info.keys()) == expected_keys

    def test_platform_info_values_are_strings(self) -> None:
        info = get_platform_info()
        for value in info.values():
            assert isinstance(value, str)

    def test_platform_system_matches(self) -> None:
        import platform

        info = get_platform_info()
        assert info["system"] == platform.system()

    def test_terminal_size_returns_tuple(self) -> None:
        result = get_terminal_size()
        assert isinstance(result, tuple)
        assert len(result) == 2
        assert isinstance(result[0], int)
        assert isinstance(result[1], int)

    def test_is_terminal_returns_bool(self) -> None:
        result = is_terminal()
        assert isinstance(result, bool)
