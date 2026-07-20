"""Tests for the application context."""

from __future__ import annotations

from pathlib import Path

from preonic.core.context import AppContext, get_context


class TestAppContext:
    def test_get_context_returns_app_context(self, monkeypatch_config_dir: Path) -> None:  # type: ignore[misc]
        ctx = get_context()
        assert isinstance(ctx, AppContext)

    def test_default_flags(self, monkeypatch_config_dir: Path) -> None:  # type: ignore[misc]
        ctx = get_context()
        assert ctx.verbose is False
        assert ctx.quiet is False
        assert ctx.json_mode is False
        assert ctx.dry_run is False

    def test_explicit_flags(self, monkeypatch_config_dir: Path) -> None:  # type: ignore[misc]
        ctx = get_context(verbose=True, json_mode=True)
        assert ctx.verbose is True
        assert ctx.json_mode is True

    def test_working_dir_defaults_to_cwd(self, monkeypatch_config_dir: Path) -> None:  # type: ignore[misc]
        ctx = get_context()
        assert ctx.working_dir == Path.cwd()

    def test_custom_working_dir(self, monkeypatch_config_dir: Path, tmp_path: Path) -> None:  # type: ignore[misc]
        ctx = get_context(working_dir=tmp_path)
        assert ctx.working_dir == tmp_path

    def test_config_is_loaded(self, monkeypatch_config_dir: Path) -> None:  # type: ignore[misc]
        ctx = get_context()
        assert ctx.config is not None
        assert ctx.config.version == 1

    def test_console_is_not_none(self, monkeypatch_config_dir: Path) -> None:  # type: ignore[misc]
        ctx = get_context()
        assert ctx.console is not None
        assert ctx.err_console is not None

    def test_platform_info_populated(self, monkeypatch_config_dir: Path) -> None:  # type: ignore[misc]
        ctx = get_context()
        assert "system" in ctx.platform_info

    def test_from_typer_context(self, monkeypatch_config_dir: Path) -> None:  # type: ignore[misc]
        import typer

        dummy = typer.Typer()

        @dummy.command()
        def _cmd() -> None:
            pass

        runner = typer.testing.CliRunner()
        result = runner.invoke(dummy, [])
        assert result.exit_code == 0

        ctx = get_context(verbose=True, json_mode=True)
        assert ctx.verbose is True
        assert ctx.json_mode is True
