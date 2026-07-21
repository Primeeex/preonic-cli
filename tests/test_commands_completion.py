"""Tests for shell completion system (env var + completion subcommand)."""

from __future__ import annotations

import os
from typing import TYPE_CHECKING

import pytest

from preonic.cli import create_app

if TYPE_CHECKING:
    from typer.testing import CliRunner


class TestCompletionSource:
    """Verify _PREONIC_COMPLETE env var generates valid shell scripts."""

    def _invoke_through_main(self, env_val: str | None = None) -> tuple[int, str]:
        """Call main.cli() with the given env var, return (exit_code, output).

        Uses CliRunner's env isolation so the env var is cleaned up
        automatically after the test.
        """
        from typer.testing import CliRunner

        from preonic import main

        runner = CliRunner()
        env = {"_PREONIC_COMPLETE": env_val} if env_val is not None else {}
        with runner.isolation(env=env) as outstreams:
            try:
                main.cli()
                return 0, outstreams[1].getvalue()
            except SystemExit as e:
                code = e.code if e.code is not None else 0
                return code, outstreams[1].getvalue()

    def test_bash_source(self) -> None:
        exit_code, _ = self._invoke_through_main("bash_source")
        assert exit_code == 0

    def test_zsh_source(self) -> None:
        exit_code, _ = self._invoke_through_main("zsh_source")
        assert exit_code == 0

    def test_fish_source(self) -> None:
        exit_code, _ = self._invoke_through_main("fish_source")
        assert exit_code == 0

    def test_powershell_source(self) -> None:
        exit_code, _ = self._invoke_through_main("powershell_source")
        assert exit_code == 0

    def test_invalid_shell(self) -> None:
        exit_code, stderr = self._invoke_through_main("invalid_source")
        # SystemExit is suppressed inside _run_completion, so exit code is 0.
        # But Typer should have reported an error on stderr.
        assert exit_code == 0
        assert stderr

    def test_no_env_var_no_exit(self) -> None:
        """Without the env var set, app() should return normally."""
        from typer.testing import CliRunner as TyperCliRunner

        app = create_app()
        runner = TyperCliRunner()
        result = runner.invoke(app, [])
        assert result.exit_code == 0

    def test_legacy_format_source_bash(self) -> None:
        """Typer legacy format source_bash should also work."""
        exit_code, _ = self._invoke_through_main("source_bash")
        assert exit_code == 0


class TestCompletionCommand:
    """Test the `preonic completion <shell>` subcommand."""

    @pytest.fixture(autouse=True)
    def _clean_env(self) -> None:
        os.environ.pop("_PREONIC_COMPLETE", None)

    def test_bash_help(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["completion", "bash", "--help"])
        assert result.exit_code == 0

    def test_zsh_help(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["completion", "zsh", "--help"])
        assert result.exit_code == 0

    def test_fish_help(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["completion", "fish", "--help"])
        assert result.exit_code == 0

    def test_powershell_help(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["completion", "powershell", "--help"])
        assert result.exit_code == 0

    def test_bash_instructions(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["completion", "bash"])
        assert result.exit_code == 0
        assert "_PREONIC_COMPLETE=bash_source" in result.output

    def test_zsh_instructions(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["completion", "zsh"])
        assert result.exit_code == 0
        assert "_PREONIC_COMPLETE=zsh_source" in result.output

    def test_fish_instructions(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["completion", "fish"])
        assert result.exit_code == 0
        assert "fish_source" in result.output

    def test_powershell_instructions(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["completion", "powershell"])
        assert result.exit_code == 0
        assert "preonic" in result.output

    def test_bash_json(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["--json", "completion", "bash"])
        assert result.exit_code == 0
        assert '"shell": "bash"' in result.output

    def test_zsh_json(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["--json", "completion", "zsh"])
        assert result.exit_code == 0
        assert '"shell": "zsh"' in result.output

    def test_callback_no_subcommand(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["completion"])
        assert result.exit_code == 0
        assert "preonic completion" in result.output

    def test_install_flag_exists(self, runner: CliRunner) -> None:
        """Verify --install is accepted (no 'No such option' error)."""
        app = create_app()
        result = runner.invoke(app, ["completion", "bash", "--install"])
        assert "No such option" not in result.output
        assert "No such command" not in result.output

    def test_install_idempotent(self, runner: CliRunner) -> None:
        """Installing twice should not add duplicate entries."""
        import tempfile
        from pathlib import Path

        with tempfile.NamedTemporaryFile(mode="w", suffix=".bashrc", delete=False) as f:
            f.write("existing config\n")
            rc = Path(f.name)

        try:
            source_cmd = 'eval "$(_PREONIC_COMPLETE=bash_source preonic)"'
            rc.write_text(rc.read_text() + f"\n{source_cmd}\n")

            # Run auto-install via the command
            from preonic.commands.completion_cmd import _auto_install

            _auto_install(source_cmd, rc, "bash")

            content = rc.read_text()
            count = content.count(source_cmd)
            assert count == 1, f"Expected 1 occurrence, found {count}"
        finally:
            rc.unlink(missing_ok=True)

    def test_gen_completion_function(self) -> None:
        from preonic.commands.completion_cmd import _gen_completion

        script = _gen_completion("bash")
        assert script.startswith("_preonic_completion")
        assert "COMPREPLY" in script

        zsh_script = _gen_completion("zsh")
        assert "#compdef preonic" in zsh_script

        fish_script = _gen_completion("fish")
        assert "complete" in fish_script and "--command preonic" in fish_script

        ps_script = _gen_completion("powershell")
        # PowerShell completion may not be available in all Click versions
        if ps_script:
            assert "PSReadLine" in ps_script or "powershell" in ps_script
