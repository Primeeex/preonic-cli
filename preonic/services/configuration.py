"""Configuration management service.

Wraps :class:`~preonic.config.ConfigManager` with higher-level operations
that commands can call directly.
"""

from __future__ import annotations

import shutil
from datetime import UTC, datetime
from typing import TYPE_CHECKING, Any

import yaml

from preonic.exceptions import ConfigError
from preonic.log import get_logger
from preonic.models.config import Config
from preonic.models.validation import ValidationResult

if TYPE_CHECKING:
    from pathlib import Path

    from preonic.config import ConfigManager

if __name__ != "__main__":
    pass

__all__ = [
    "ConfigurationService",
]

log = get_logger(__name__)


class ConfigurationService:
    """High-level configuration management operations."""

    @staticmethod
    def get_config() -> Any:
        """Return the loaded Config object."""
        from preonic.config import load_config

        return load_config().config

    @staticmethod
    def get_manager() -> ConfigManager:
        """Return the ConfigManager singleton (loaded)."""
        from preonic.config import ConfigManager

        manager = ConfigManager.get_instance()
        if not manager._loaded:
            manager.load()
        return manager

    @staticmethod
    def get_value(dotted_key: str) -> Any:
        """Get a value from the config using dot notation."""
        config = ConfigurationService.get_config()
        parts = dotted_key.split(".")
        target: Any = config
        for part in parts:
            if hasattr(target, part):
                target = getattr(target, part)
            else:
                raise ConfigError(f"Unknown config key: {dotted_key}")
        return target

    @staticmethod
    def set_value(dotted_key: str, value: str) -> None:
        """Set a value in the config and persist."""
        manager = ConfigurationService.get_manager()
        config = manager.config

        parts = dotted_key.split(".")
        target: Any = config
        for part in parts[:-1]:
            if hasattr(target, part):
                target = getattr(target, part)
            else:
                raise ConfigError(f"Unknown config section: {part}")

        attr = parts[-1]
        if not hasattr(target, attr):
            raise ConfigError(f"Unknown config key: {dotted_key}")

        current = getattr(target, attr)
        if isinstance(current, bool):
            parsed: Any = value.lower() in ("true", "1", "yes")
        elif isinstance(current, int):
            try:
                parsed = int(value)
            except (ValueError, TypeError) as exc:
                raise ConfigError(f"Invalid integer value: {value}") from exc
        elif isinstance(current, float):
            try:
                parsed = float(value)
            except (ValueError, TypeError) as exc:
                raise ConfigError(f"Invalid float value: {value}") from exc
        else:
            parsed = value

        setattr(target, attr, parsed)
        manager.save()

    @staticmethod
    def unset_value(dotted_key: str) -> None:
        """Reset a config value to its default and persist."""
        default = Config()
        parts = dotted_key.split(".")

        default_target: Any = default
        for part in parts[:-1]:
            if hasattr(default_target, part):
                default_target = getattr(default_target, part)

        attr = parts[-1]
        default_value = getattr(default_target, attr) if hasattr(default_target, attr) else None

        manager = ConfigurationService.get_manager()
        target: Any = manager.config
        for part in parts[:-1]:
            if hasattr(target, part):
                target = getattr(target, part)

        if hasattr(target, attr):
            setattr(target, attr, default_value)
            manager.save()

    @staticmethod
    def reset_config() -> Path | None:
        """Backup the current config file and create a fresh default.

        Returns the backup path if a backup was made, or ``None``.
        """
        manager = ConfigurationService.get_manager()
        backup_path: Path | None = None

        if manager.config_file.exists():
            timestamp = datetime.now(tz=UTC).strftime("%Y%m%d_%H%M%S")
            backup_path = manager.config_file.with_suffix(f".yaml.bak.{timestamp}")
            shutil.copy2(manager.config_file, backup_path)
            log.info("Backed up config to %s", backup_path)

        from preonic.models.config import Config

        manager._config = Config()
        manager.save()
        log.info("Reset configuration to defaults")
        return backup_path

    @staticmethod
    def validate_config() -> ValidationResult:
        """Validate the current configuration file."""
        manager = ConfigurationService.get_manager()
        if not manager.config_file.exists():
            return ValidationResult.ok("No config file found — using defaults")

        try:
            raw = manager.config_file.read_text(encoding="utf-8")
            data = yaml.safe_load(raw)
            if data is None:
                return ValidationResult.ok("Config file is empty — using defaults")
            Config.model_validate(data)
        except yaml.YAMLError as exc:
            return ValidationResult.fail(f"Invalid YAML: {exc}")
        except Exception as exc:
            return ValidationResult.fail(f"Invalid configuration: {exc}")

        return ValidationResult.ok("Configuration is valid")

    @staticmethod
    def get_config_path() -> Path:
        manager = ConfigurationService.get_manager()
        return manager.config_file

    @staticmethod
    def get_config_dir() -> Path:
        manager = ConfigurationService.get_manager()
        return manager.config_dir

    @staticmethod
    def export_yaml() -> str:
        """Return the current config as a YAML string."""
        config = ConfigurationService.get_config()
        data = config.model_dump()
        return str(yaml.safe_dump(data, default_flow_style=False, sort_keys=False))

    @staticmethod
    def get_all_values() -> dict[str, Any]:
        """Return the full config as a flat dotted-key dictionary."""
        config = ConfigurationService.get_config()
        data = config.model_dump()
        flat: dict[str, Any] = {}

        def _flatten(obj: Any, prefix: str = "") -> None:
            if isinstance(obj, dict):
                for k, v in obj.items():
                    _flatten(v, f"{prefix}{k}." if prefix else k)
            else:
                flat[prefix] = obj

        _flatten(data)
        return flat
