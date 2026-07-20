"""Shared test fixtures."""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest
from typer.testing import CliRunner

from preonic.config import ConfigManager

if TYPE_CHECKING:
    from pathlib import Path

    from preonic.core.context import AppContext


@pytest.fixture()
def runner() -> CliRunner:
    """Return a Typer CLI runner for integration tests."""
    return CliRunner()


@pytest.fixture()
def config_dir(tmp_path: Path) -> Path:
    """Provide a temporary configuration directory."""
    cfg = tmp_path / "config"
    cfg.mkdir()
    return cfg


@pytest.fixture(autouse=True)
def _reset_config_manager() -> None:  # type: ignore[misc]
    """Reset the ConfigManager singleton before every test."""
    ConfigManager.reset()
    yield
    ConfigManager.reset()


@pytest.fixture()
def monkeypatch_config_dir(monkeypatch: pytest.MonkeyPatch, config_dir: Path) -> Path:  # type: ignore[misc]
    """Redirect preonic's config directory to a temporary path."""
    monkeypatch.setattr(
        "preonic.config.get_config_dir",
        lambda: config_dir,
    )
    return config_dir


# ------------------------------------------------------------------
# New Stage 2 fixtures
# ------------------------------------------------------------------


@pytest.fixture()
def app_context(monkeypatch_config_dir: Path) -> AppContext:  # type: ignore[misc]
    """Provide an :class:`AppContext` wired to a temporary directory."""
    from preonic.core.context import get_context

    return get_context(verbose=False, quiet=False, json_mode=False)


@pytest.fixture()
def verbose_context(monkeypatch_config_dir: Path) -> AppContext:  # type: ignore[misc]
    """Provide a verbose :class:`AppContext`."""
    from preonic.core.context import get_context

    return get_context(verbose=True, quiet=False)


@pytest.fixture()
def json_context(monkeypatch_config_dir: Path) -> AppContext:  # type: ignore[misc]
    """Provide a JSON-mode :class:`AppContext`."""
    from preonic.core.context import get_context

    return get_context(verbose=False, quiet=False, json_mode=True)


@pytest.fixture()
def tmp_fs(tmp_path: Path) -> Path:
    """Provide a temporary directory pre-created with a ``work/`` sub-directory."""
    work = tmp_path / "work"
    work.mkdir()
    return work


@pytest.fixture()
def sample_files(tmp_fs: Path) -> dict[str, Path]:
    """Create a set of sample files for filesystem tests."""
    files: dict[str, Path] = {}
    for name in ("hello.txt", "data.json", "image.png", "script.py"):
        p = tmp_fs / name
        p.write_text(f"content of {name}", encoding="utf-8")
        files[name] = p
    subdir = tmp_fs / "subdir"
    subdir.mkdir()
    nested = subdir / "nested.txt"
    nested.write_text("nested content", encoding="utf-8")
    files["subdir/nested.txt"] = nested
    return files


@pytest.fixture()
def capsys_output(capsys: pytest.CaptureFixture[str]) -> _CapsysHelper:
    return _CapsysHelper(capsys)


class _CapsysHelper:
    """Lightweight wrapper for capturing and asserting console output."""

    def __init__(self, capsys: pytest.CaptureFixture[str]) -> None:
        self._capsys = capsys

    def contains(self, text: str) -> bool:
        out = self._capsys.readouterr()
        return text in out.out or text in out.err

    def get_stdout(self) -> str:
        return self._capsys.readouterr().out

    def get_stderr(self) -> str:
        return self._capsys.readouterr().err
