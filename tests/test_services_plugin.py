from __future__ import annotations

from pathlib import Path

import pytest

from preonic.exceptions import CommandError
from preonic.services.plugin import PluginInfo, PluginService


class TestPluginService:
    def test_set_and_get_plugin_dir(self, tmp_path: Path) -> None:
        d = tmp_path / "my_plugins"
        d.mkdir()
        PluginService.set_plugin_dir(d)
        assert PluginService.get_plugin_dir() == d

    def test_list_plugins_empty(self, tmp_path: Path) -> None:
        PluginService.set_plugin_dir(tmp_path)
        assert PluginService.list_plugins() == []

    def test_list_plugins_with_files(self, tmp_path: Path) -> None:
        PluginService.set_plugin_dir(tmp_path)
        (tmp_path / "hello.py").write_text("print('hello')", encoding="utf-8")
        (tmp_path / "world.py").write_text("print('world')", encoding="utf-8")
        plugins = PluginService.list_plugins()
        assert len(plugins) == 2
        names = {p.name for p in plugins}
        assert names == {"hello", "world"}

    def test_list_plugins_skips_underscore(self, tmp_path: Path) -> None:
        PluginService.set_plugin_dir(tmp_path)
        (tmp_path / "_private.py").write_text("", encoding="utf-8")
        (tmp_path / "_internal").mkdir()
        assert PluginService.list_plugins() == []

    def test_list_plugins_with_dirs(self, tmp_path: Path) -> None:
        PluginService.set_plugin_dir(tmp_path)
        (tmp_path / "mypack").mkdir()
        (tmp_path / "mypack" / "__init__.py").write_text("", encoding="utf-8")
        (tmp_path / "other").mkdir()
        plugins = PluginService.list_plugins()
        assert len(plugins) == 2
        dir_plugin = next(p for p in plugins if p.name == "mypack")
        assert dir_plugin.path.is_dir()
        assert dir_plugin.metadata.get("has_init") is True
        other_plugin = next(p for p in plugins if p.name == "other")
        assert other_plugin.metadata.get("has_init") is None

    def test_plugin_info_by_dir(self, tmp_path: Path) -> None:
        PluginService.set_plugin_dir(tmp_path)
        (tmp_path / "mypack").mkdir()
        info = PluginService.plugin_info("mypack")
        assert info.name == "mypack"
        assert info.path == tmp_path / "mypack"

    def test_plugin_info_by_file(self, tmp_path: Path) -> None:
        PluginService.set_plugin_dir(tmp_path)
        (tmp_path / "simple.py").write_text("", encoding="utf-8")
        info = PluginService.plugin_info("simple")
        assert info.name == "simple"
        assert info.path == tmp_path / "simple.py"

    def test_plugin_info_not_found(self, tmp_path: Path) -> None:
        PluginService.set_plugin_dir(tmp_path)
        with pytest.raises(CommandError, match="Plugin not found"):
            PluginService.plugin_info("nonexistent")

    def test_install_plugin_from_string(self, tmp_path: Path) -> None:
        PluginService.set_plugin_dir(tmp_path)
        dest = PluginService.install_plugin("hello", "print('hello')")
        assert dest == tmp_path / "hello.py"
        assert dest.read_text(encoding="utf-8") == "print('hello')"

    def test_install_plugin_from_path(self, tmp_path: Path) -> None:
        PluginService.set_plugin_dir(tmp_path)
        src_dir = tmp_path / "src"
        src_dir.mkdir()
        src = src_dir / "source.py"
        src.write_text("x = 1", encoding="utf-8")
        dest = PluginService.install_plugin("source", src)
        assert dest.exists()
        dest_path = tmp_path / "source.py"
        assert dest == dest_path
        assert dest_path.read_text(encoding="utf-8") == "x = 1"

    def test_remove_plugin_file(self, tmp_path: Path) -> None:
        PluginService.set_plugin_dir(tmp_path)
        (tmp_path / "toremove.py").write_text("", encoding="utf-8")
        PluginService.remove_plugin("toremove")
        assert not (tmp_path / "toremove.py").exists()

    def test_remove_plugin_dir(self, tmp_path: Path) -> None:
        PluginService.set_plugin_dir(tmp_path)
        d = tmp_path / "toremove"
        d.mkdir()
        (d / "__init__.py").write_text("", encoding="utf-8")
        PluginService.remove_plugin("toremove")
        assert not d.exists()

    def test_remove_plugin_not_found(self, tmp_path: Path) -> None:
        PluginService.set_plugin_dir(tmp_path)
        with pytest.raises(CommandError, match="Plugin not found"):
            PluginService.remove_plugin("nonexistent")

    def test_discover(self, tmp_path: Path) -> None:
        PluginService.set_plugin_dir(tmp_path)
        (tmp_path / "alpha.py").write_text("", encoding="utf-8")
        discovered = PluginService.discover()
        assert len(discovered) == 1
        assert discovered[0].name == "alpha"


class TestPluginInfo:
    def test_plugin_info_defaults(self) -> None:
        info = PluginInfo(name="test", path=Path("/tmp/test.py"))
        assert info.name == "test"
        assert info.enabled is True

    def test_plugin_info_to_dict(self) -> None:
        info = PluginInfo(name="test", path=Path("/tmp/test.py"))
        d = info.to_dict()
        assert d["name"] == "test"
        assert d["enabled"] is True
        assert d["path"] == "/tmp/test.py"
        assert d["metadata"] == {}

    def test_plugin_info_metadata(self) -> None:
        info = PluginInfo(name="test", path=Path("/tmp/test.py"))
        info._metadata["has_init"] = True
        meta = info.metadata
        assert meta == {"has_init": True}
        # verify it returns a copy (mutating the returned copy doesn't affect source)
        info._metadata["extra"] = "value"
        assert meta == {"has_init": True}

    def test_plugin_info_enabled_false(self) -> None:
        info = PluginInfo(name="test", path=Path("/tmp/test.py"), enabled=False)
        assert info.enabled is False
