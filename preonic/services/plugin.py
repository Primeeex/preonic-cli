"""Plugin discovery and management service."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from preonic.exceptions import CommandError

__all__ = [
    "PluginInfo",
    "PluginService",
]

_PLUGIN_DIR: Path | None = None


def _get_plugin_dir() -> Path:
    global _PLUGIN_DIR
    if _PLUGIN_DIR is not None:
        return _PLUGIN_DIR
    from preonic.utils.paths import get_data_dir

    _PLUGIN_DIR = get_data_dir() / "plugins"
    _PLUGIN_DIR.mkdir(parents=True, exist_ok=True)
    return _PLUGIN_DIR


class PluginInfo:
    """Metadata for a discovered plugin."""

    def __init__(self, name: str, path: Path, enabled: bool = True) -> None:
        self.name = name
        self.path = path
        self.enabled = enabled
        self._metadata: dict[str, Any] = {}

    @property
    def metadata(self) -> dict[str, Any]:
        return dict(self._metadata)

    def to_dict(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "path": str(self.path),
            "enabled": self.enabled,
            "metadata": self._metadata,
        }


class PluginService:
    """Discover, list, and manage CLI plugins."""

    @staticmethod
    def set_plugin_dir(path: Path) -> None:
        global _PLUGIN_DIR
        _PLUGIN_DIR = path

    @staticmethod
    def get_plugin_dir() -> Path:
        return _get_plugin_dir()

    @staticmethod
    def list_plugins() -> list[PluginInfo]:
        plugins: list[PluginInfo] = []
        plugin_dir = _get_plugin_dir()
        if not plugin_dir.exists():
            return plugins
        for item in sorted(plugin_dir.iterdir()):
            if item.is_dir() and not item.name.startswith("_"):
                info = PluginInfo(name=item.name, path=item)
                plugin_init = item / "__init__.py"
                if plugin_init.exists():
                    info._metadata["has_init"] = True
                plugins.append(info)
            elif item.suffix == ".py" and not item.name.startswith("_"):
                info = PluginInfo(name=item.stem, path=item)
                plugins.append(info)
        return plugins

    @staticmethod
    def plugin_info(name: str) -> PluginInfo:
        plugin_dir = _get_plugin_dir()
        dir_path = plugin_dir / name
        file_path = plugin_dir / f"{name}.py"
        if dir_path.exists() and dir_path.is_dir():
            return PluginInfo(name=name, path=dir_path)
        if file_path.exists():
            return PluginInfo(name=name, path=file_path)
        raise CommandError(f"Plugin not found: {name}")

    @staticmethod
    def install_plugin(name: str, source: str | Path) -> Path:
        plugin_dir = _get_plugin_dir()
        if isinstance(source, Path):
            dest = plugin_dir / source.name
            import shutil

            shutil.copy2(source, dest)
            return dest
        dest = plugin_dir / f"{name}.py"
        dest.write_text(source, encoding="utf-8")
        return dest

    @staticmethod
    def remove_plugin(name: str) -> None:
        plugin_dir = _get_plugin_dir()
        dir_path = plugin_dir / name
        file_path = plugin_dir / f"{name}.py"
        if dir_path.exists():
            import shutil

            shutil.rmtree(dir_path)
        elif file_path.exists():
            file_path.unlink()
        else:
            raise CommandError(f"Plugin not found: {name}")

    @staticmethod
    def discover() -> list[PluginInfo]:
        return PluginService.list_plugins()
