"""Configuration management with multi-source precedence.

Precedence order (highest wins):
    1. CLI flags
    2. Environment variables (``PREONIC_*``)
    3. Configuration file
    4. Built-in defaults
"""

from __future__ import annotations

import os
from typing import TYPE_CHECKING, Any

import yaml

from preonic.constants import CONFIG_FILENAME
from preonic.exceptions import ConfigError
from preonic.log import get_logger
from preonic.models.config import Config
from preonic.utils.paths import get_config_dir

if TYPE_CHECKING:
    from pathlib import Path

__all__ = [
    "ConfigManager",
    "load_config",
]

log = get_logger(__name__)


class ConfigManager:
    """Singleton manager that loads, merges, and persists configuration."""

    _instance: ConfigManager | None = None

    def __init__(self) -> None:
        self._config: Config = Config()
        self._config_dir: Path = get_config_dir()
        self._config_file: Path = self._config_dir / CONFIG_FILENAME
        self._loaded: bool = False

    # ------------------------------------------------------------------
    # Singleton access
    # ------------------------------------------------------------------

    @classmethod
    def get_instance(cls) -> ConfigManager:
        """Return the shared :class:`ConfigManager` instance."""
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    @classmethod
    def reset(cls) -> None:
        """Reset the singleton (useful in tests)."""
        cls._instance = None

    # ------------------------------------------------------------------
    # Properties
    # ------------------------------------------------------------------

    @property
    def config(self) -> Config:
        return self._config

    @property
    def config_dir(self) -> Path:
        return self._config_dir

    @property
    def config_file(self) -> Path:
        return self._config_file

    # ------------------------------------------------------------------
    # Loading
    # ------------------------------------------------------------------

    def load(self) -> Config:
        """Load configuration from all sources and return the merged result."""
        self._load_defaults()
        self._load_file()
        self._load_env_overrides()
        self._loaded = True
        log.debug("Configuration loaded from %d source(s)", 1 + int(self._config_file.exists()))
        return self._config

    def _load_defaults(self) -> None:
        self._config = Config()

    def _load_file(self) -> None:
        if not self._config_file.exists():
            log.debug("No config file at %s — using defaults", self._config_file)
            return
        try:
            raw = self._config_file.read_text(encoding="utf-8")
            data = yaml.safe_load(raw)
            if data is not None:
                self._config = Config.model_validate(data)
                log.debug("Loaded config from %s", self._config_file)
        except yaml.YAMLError as exc:
            raise ConfigError(f"Invalid YAML in config file: {exc}") from exc
        except Exception as exc:
            raise ConfigError(f"Failed to load config: {exc}") from exc

    def _load_env_overrides(self) -> None:
        prefix = "PREONIC_"
        for key, value in os.environ.items():
            if not key.startswith(prefix):
                continue
            config_key = key[len(prefix) :].lower().replace("__", ".")
            self._apply_override(config_key, value)
            log.debug("Config override from env: %s=%s", key, value)

    # ------------------------------------------------------------------
    # CLI overrides
    # ------------------------------------------------------------------

    def apply_overrides(self, **kwargs: Any) -> None:
        """Apply key-value overrides (typically from CLI flags).

        Keys use dot notation, e.g. ``output.verbose``.
        """
        for key, value in kwargs.items():
            if value is not None:
                self._apply_override(key, value)

    def _apply_override(self, dotted_key: str, value: Any) -> None:
        parts = dotted_key.split(".")
        target: Any = self._config
        for part in parts[:-1]:
            target = getattr(target, part, None)
            if target is None:
                return
        attr = parts[-1]
        if not hasattr(target, attr):
            return
        current = getattr(target, attr)
        if isinstance(current, bool):
            value = str(value).lower() in ("true", "1", "yes")
        elif isinstance(current, int):
            try:
                value = int(value)
            except (ValueError, TypeError):
                return
        setattr(target, attr, value)

    # ------------------------------------------------------------------
    # Persistence
    # ------------------------------------------------------------------

    def save(self) -> None:
        """Write the current configuration to disk."""
        self._config_dir.mkdir(parents=True, exist_ok=True)
        data = self._config.model_dump()
        self._config_file.write_text(
            yaml.safe_dump(data, default_flow_style=False, sort_keys=False),
            encoding="utf-8",
        )
        log.debug("Configuration saved to %s", self._config_file)

    def ensure_defaults(self) -> None:
        """Create a default config file if none exists."""
        if not self._config_file.exists():
            self.save()
            log.debug("Created default config at %s", self._config_file)


def load_config() -> ConfigManager:
    """Convenience helper: get the singleton, load, and return it."""
    manager = ConfigManager.get_instance()
    manager.load()
    return manager
