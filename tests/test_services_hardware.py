"""Tests for HardwareService."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import pytest


class TestHardwareService:
    def test_info_basic(self) -> None:
        from preonic.services.hardware_service import HardwareService

        data = HardwareService.info()
        assert "cpu" in data
        assert "ram" in data
        assert "storage" in data
        assert "swap" in data

    def test_info_no_psutil(self, monkeypatch: pytest.MonkeyPatch) -> None:
        import builtins

        original_import = builtins.__import__

        def mock_import(name, *args, **kwargs):
            if name == "psutil":
                raise ImportError("No psutil")
            return original_import(name, *args, **kwargs)

        monkeypatch.setattr(builtins, "__import__", mock_import)
        from preonic.services.hardware_service import HardwareService

        data = HardwareService.info()
        assert data == {}  # empty when psutil unavailable
