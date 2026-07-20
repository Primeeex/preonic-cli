"""Tests for data models."""

from __future__ import annotations

import pytest

from preonic.models.config import Config, LoggingConfig, OutputConfig, UpdateConfig


class TestLoggingConfig:
    def test_defaults(self) -> None:
        cfg = LoggingConfig()
        assert cfg.level == "WARNING"
        assert cfg.file is None
        assert cfg.max_size_mb == 10
        assert cfg.backup_count == 3

    def test_custom_values(self) -> None:
        cfg = LoggingConfig(level="DEBUG", file="/tmp/test.log", max_size_mb=50)
        assert cfg.level == "DEBUG"
        assert cfg.file == "/tmp/test.log"
        assert cfg.max_size_mb == 50


class TestOutputConfig:
    def test_defaults(self) -> None:
        cfg = OutputConfig()
        assert cfg.color is True
        assert cfg.json_mode is False
        assert cfg.verbose is False
        assert cfg.quiet is False

    def test_json_mode(self) -> None:
        cfg = OutputConfig(json_mode=True, color=False)
        assert cfg.json_mode is True
        assert cfg.color is False


class TestUpdateConfig:
    def test_defaults(self) -> None:
        cfg = UpdateConfig()
        assert cfg.check is True
        assert cfg.last_checked is None


class TestConfig:
    def test_defaults(self) -> None:
        cfg = Config()
        assert cfg.version == 1
        assert isinstance(cfg.logging, LoggingConfig)
        assert isinstance(cfg.output, OutputConfig)
        assert isinstance(cfg.update, UpdateConfig)

    def test_round_trip_serialization(self) -> None:
        cfg = Config(logging=LoggingConfig(level="DEBUG"), output=OutputConfig(json_mode=True))
        data = cfg.model_dump()
        restored = Config.model_validate(data)
        assert restored.logging.level == "DEBUG"
        assert restored.output.json_mode is True

    def test_rejects_extra_fields(self) -> None:
        with pytest.raises(Exception, match="extra"):
            Config.model_validate({"version": 1, "bogus": True})

    def test_partial_override(self) -> None:
        data = {"version": 2, "output": {"json": True}}
        cfg = Config.model_validate(data)
        assert cfg.version == 2
        assert cfg.output.json_mode is True
        assert cfg.output.color is True  # default preserved
