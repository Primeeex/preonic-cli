"""Tests for the configuration system."""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest
import yaml

from preonic.config import ConfigManager, load_config
from preonic.exceptions import ConfigError
from preonic.models.config import Config

if TYPE_CHECKING:
    from pathlib import Path


class TestConfigModel:
    """Tests for the Pydantic configuration model."""

    def test_default_config(self) -> None:
        cfg = Config()
        assert cfg.version == 1
        assert cfg.logging.level == "WARNING"
        assert cfg.output.color is True
        assert cfg.output.json_mode is False
        assert cfg.update.check is True

    def test_config_rejects_unknown_fields(self) -> None:
        with pytest.raises(Exception, match="extra"):
            Config.model_validate({"unknown_key": "value"})


class TestConfigManager:
    """Tests for ConfigManager."""

    def test_singleton_behavior(self) -> None:
        a = ConfigManager.get_instance()
        b = ConfigManager.get_instance()
        assert a is b

    def test_reset_creates_new_instance(self) -> None:
        a = ConfigManager.get_instance()
        ConfigManager.reset()
        b = ConfigManager.get_instance()
        assert a is not b

    def test_load_defaults_when_no_file(self, monkeypatch_config_dir: Path) -> None:
        manager = ConfigManager.get_instance()
        manager.load()
        assert manager.config.version == 1

    def test_load_from_yaml_file(self, monkeypatch_config_dir: Path) -> None:
        config_file = monkeypatch_config_dir / "config.yaml"
        data = {
            "version": 1,
            "logging": {"level": "DEBUG"},
            "output": {"color": False, "json": True, "verbose": False, "quiet": False},
            "update": {"check": False},
        }
        config_file.write_text(yaml.safe_dump(data), encoding="utf-8")

        manager = ConfigManager.get_instance()
        manager.load()
        assert manager.config.logging.level == "DEBUG"
        assert manager.config.output.color is False
        assert manager.config.output.json_mode is True

    def test_load_invalid_yaml_raises_error(self, monkeypatch_config_dir: Path) -> None:
        config_file = monkeypatch_config_dir / "config.yaml"
        config_file.write_text(": :\n  bad: [yaml: {broken", encoding="utf-8")

        manager = ConfigManager.get_instance()
        with pytest.raises(ConfigError, match="Invalid YAML"):
            manager.load()

    def test_env_overrides(
        self, monkeypatch_config_dir: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv("PREONIC_LOGGING__LEVEL", "DEBUG")
        manager = ConfigManager.get_instance()
        manager.load()
        assert manager.config.logging.level == "DEBUG"

    def test_cli_overrides(self, monkeypatch_config_dir: Path) -> None:
        manager = ConfigManager.get_instance()
        manager.load()
        manager.apply_overrides(**{"output.verbose": True, "output.quiet": False})
        assert manager.config.output.verbose is True
        assert manager.config.output.quiet is False

    def test_save_and_reload(self, monkeypatch_config_dir: Path) -> None:
        manager = ConfigManager.get_instance()
        manager.load()
        manager.config.logging.level = "ERROR"
        manager.save()

        ConfigManager.reset()
        manager2 = ConfigManager.get_instance()
        manager2.load()
        assert manager2.config.logging.level == "ERROR"

    def test_config_file_property(self, monkeypatch_config_dir: Path) -> None:
        manager = ConfigManager.get_instance()
        assert manager.config_file.parent == monkeypatch_config_dir

    def test_ensure_defaults_creates_file(self, monkeypatch_config_dir: Path) -> None:
        manager = ConfigManager.get_instance()
        manager.load()
        manager.ensure_defaults()
        assert manager.config_file.exists()


class TestLoadConfigConvenience:
    """Tests for the ``load_config()`` convenience function."""

    def test_returns_config_manager(self, monkeypatch_config_dir: Path) -> None:
        result = load_config()
        assert isinstance(result, ConfigManager)
        assert result.config.version == 1
