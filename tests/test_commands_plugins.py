from __future__ import annotations

from typing import TYPE_CHECKING

from preonic.cli import create_app
from preonic.services.plugin import PluginService

if TYPE_CHECKING:
    from pathlib import Path

    from typer.testing import CliRunner


class TestPluginsCommand:
    def test_help(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["plugins", "--help"])
        assert result.exit_code == 0

    def test_list_empty(self, runner: CliRunner, tmp_path: Path) -> None:
        PluginService.set_plugin_dir(tmp_path)
        app = create_app()
        result = runner.invoke(app, ["plugins", "list"])
        assert result.exit_code == 0
        assert "No plugins installed" in result.output

    def test_list_with_plugins(self, runner: CliRunner, tmp_path: Path) -> None:
        PluginService.set_plugin_dir(tmp_path)
        (tmp_path / "hello.py").write_text("x = 1", encoding="utf-8")
        app = create_app()
        result = runner.invoke(app, ["plugins", "list"])
        assert result.exit_code == 0
        assert "hello" in result.output

    def test_list_json(self, runner: CliRunner, tmp_path: Path) -> None:
        PluginService.set_plugin_dir(tmp_path)
        (tmp_path / "hello.py").write_text("x = 1", encoding="utf-8")
        app = create_app()
        result = runner.invoke(app, ["--json", "plugins", "list"])
        assert result.exit_code == 0
        assert "hello" in result.output

    def test_info_found(self, runner: CliRunner, tmp_path: Path) -> None:
        PluginService.set_plugin_dir(tmp_path)
        (tmp_path / "mytest.py").write_text("", encoding="utf-8")
        app = create_app()
        result = runner.invoke(app, ["plugins", "info", "mytest"])
        assert result.exit_code == 0
        assert "mytest" in result.output

    def test_info_not_found(self, runner: CliRunner, tmp_path: Path) -> None:
        PluginService.set_plugin_dir(tmp_path)
        app = create_app()
        result = runner.invoke(app, ["plugins", "info", "nonexistent"])
        assert result.exit_code != 0
        assert "Plugin not found" in result.output

    def test_info_json(self, runner: CliRunner, tmp_path: Path) -> None:
        PluginService.set_plugin_dir(tmp_path)
        (tmp_path / "jp.py").write_text("", encoding="utf-8")
        app = create_app()
        result = runner.invoke(app, ["--json", "plugins", "info", "jp"])
        assert result.exit_code == 0
        assert '"name": "jp"' in result.output

    def test_install(self, runner: CliRunner, tmp_path: Path) -> None:
        PluginService.set_plugin_dir(tmp_path)
        app = create_app()
        result = runner.invoke(app, ["plugins", "install", "newplug", "--source", "print('hello')"])
        assert result.exit_code == 0
        assert "Installed" in result.output
        assert (tmp_path / "newplug.py").exists()

    def test_install_json(self, runner: CliRunner, tmp_path: Path) -> None:
        PluginService.set_plugin_dir(tmp_path)
        app = create_app()
        result = runner.invoke(app, ["--json", "plugins", "install", "p", "--source", "x = 1"])
        assert result.exit_code == 0
        assert '"installed"' in result.output

    def test_remove(self, runner: CliRunner, tmp_path: Path) -> None:
        PluginService.set_plugin_dir(tmp_path)
        (tmp_path / "old.py").write_text("", encoding="utf-8")
        app = create_app()
        result = runner.invoke(app, ["plugins", "remove", "old"])
        assert result.exit_code == 0
        assert "Removed" in result.output
        assert not (tmp_path / "old.py").exists()

    def test_remove_not_found(self, runner: CliRunner, tmp_path: Path) -> None:
        PluginService.set_plugin_dir(tmp_path)
        app = create_app()
        result = runner.invoke(app, ["plugins", "remove", "ghost"])
        assert result.exit_code != 0

    def test_remove_json(self, runner: CliRunner, tmp_path: Path) -> None:
        PluginService.set_plugin_dir(tmp_path)
        (tmp_path / "gone.py").write_text("", encoding="utf-8")
        app = create_app()
        result = runner.invoke(app, ["--json", "plugins", "remove", "gone"])
        assert result.exit_code == 0
        assert '"removed"' in result.output

    def test_callback_no_subcommand(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["plugins"])
        assert result.exit_code == 0
        assert "preonic plugins --help" in result.output

    def test_enable(self, runner: CliRunner, tmp_path: Path) -> None:
        PluginService.set_plugin_dir(tmp_path)
        (tmp_path / "testplug.py").write_text("x = 1", encoding="utf-8")
        app = create_app()
        result = runner.invoke(app, ["plugins", "enable", "testplug"])
        assert result.exit_code == 0

    def test_enable_not_found(self, runner: CliRunner, tmp_path: Path) -> None:
        PluginService.set_plugin_dir(tmp_path)
        app = create_app()
        result = runner.invoke(app, ["plugins", "enable", "nonexistent"])
        assert result.exit_code != 0

    def test_disable(self, runner: CliRunner, tmp_path: Path) -> None:
        PluginService.set_plugin_dir(tmp_path)
        (tmp_path / "testplug.py").write_text("x = 1", encoding="utf-8")
        app = create_app()
        result = runner.invoke(app, ["plugins", "disable", "testplug"])
        assert result.exit_code == 0

    def test_disable_not_found(self, runner: CliRunner, tmp_path: Path) -> None:
        PluginService.set_plugin_dir(tmp_path)
        app = create_app()
        result = runner.invoke(app, ["plugins", "disable", "nonexistent"])
        assert result.exit_code != 0

    def test_search(self, runner: CliRunner, tmp_path: Path) -> None:
        PluginService.set_plugin_dir(tmp_path)
        app = create_app()
        result = runner.invoke(app, ["plugins", "search", "test"])
        assert result.exit_code == 0

    def test_update(self, runner: CliRunner, tmp_path: Path) -> None:
        PluginService.set_plugin_dir(tmp_path)
        (tmp_path / "testplug.py").write_text("x = 1", encoding="utf-8")
        app = create_app()
        result = runner.invoke(app, ["plugins", "update", "testplug"])
        assert result.exit_code == 0
