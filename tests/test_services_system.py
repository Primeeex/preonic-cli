"""Tests for SystemService."""

from __future__ import annotations

import pytest

from preonic.exceptions import CommandError


@pytest.fixture(autouse=True)
def _mock_psutil(monkeypatch: pytest.MonkeyPatch) -> None:
    import builtins
    import sys

    sys.modules.pop("psutil", None)

    class FakeProcess:
        def __init__(self) -> None:
            self.info = {"pid": 1, "name": "init", "cpu_percent": 0.0, "memory_percent": 0.1, "create_time": 1000000, "username": "root", "status": "running"}  # fmt: skip

    class FakePsutil:
        @staticmethod
        def boot_time() -> int:
            return 1000000

        @staticmethod
        def cpu_count(*, logical: bool = False) -> int:
            return 8 if not logical else 16

        @staticmethod
        def cpu_percent(*, interval: float = 0.1, percpu: bool = False) -> float | list[float]:
            if percpu:
                return [5.0] * 16
            return 25.0

        @staticmethod
        def cpu_freq():
            class Freq:
                current = 2400.0
                min = 800.0
                max = 4800.0

            return Freq()

        @staticmethod
        def virtual_memory():
            class Mem:
                total = 17179869184
                available = 8589934592
                used = 8589934592
                percent = 50.0

            return Mem()

        @staticmethod
        def swap_memory():
            class Swap:
                total = 2147483648
                used = 1073741824
                free = 1073741824
                percent = 50.0

            return Swap()

        @staticmethod
        def disk_partitions():
            class Part:
                device = "/dev/sda1"
                mountpoint = "/"
                fstype = "ext4"

            return [Part()]

        @staticmethod
        def disk_usage(_path: str):
            class Usage:
                total = 107374182400
                used = 53687091200
                free = 53687091200
                percent = 50.0

            return Usage()

        @staticmethod
        def net_if_addrs():
            class Addr:
                family = 2
                address = "192.168.1.1"
                netmask = "255.255.255.0"

            return {"eth0": [Addr()]}

        @staticmethod
        def net_if_stats():
            class Stats:
                isup = True
                speed = 1000
                mtu = 1500

            return {"eth0": Stats()}

        @staticmethod
        def net_io_counters():
            class Counters:
                bytes_sent = 1000000
                bytes_recv = 2000000
                packets_sent = 5000
                packets_recv = 10000

            return Counters()

        @staticmethod
        def pids() -> list[int]:
            return [1, 2, 3]

        @staticmethod
        def sensors_battery():
            class Battery:
                percent = 85.0
                power_plugged = True
                secsleft = -1

            return Battery()

        @staticmethod
        def process_iter(attrs: list[str] | None = None):
            proc = FakeProcess()
            return [proc]

    original_import = builtins.__import__

    def mock_import(
        name: str,
        globals_: dict[str, object] | None = None,
        locals_: dict[str, object] | None = None,
        fromlist: tuple[str, ...] = (),
        level: int = 0,
    ) -> object:
        if name == "psutil":
            return FakePsutil
        return original_import(name, globals_, locals_, fromlist, level)

    monkeypatch.setattr(builtins, "__import__", mock_import)


class TestSystemService:
    def test_info_basic(self) -> None:
        from preonic.services.system_service import SystemService

        data = SystemService.info()
        assert "os" in data
        assert "cpu" in data
        assert "memory" in data
        assert "disks" in data
        assert data["cpu"]["physical_cores"] == 8
        assert data["cpu"]["logical_cores"] == 16
        assert data["memory"]["total_bytes"] == 17179869184

    def test_info_without_psutil(self, monkeypatch: pytest.MonkeyPatch) -> None:
        import builtins
        import sys

        sys.modules.pop("psutil", None)
        original_import = builtins.__import__

        def mock_import(
            name: str,
            globals_: dict[str, object] | None = None,
            locals_: dict[str, object] | None = None,
            fromlist: tuple[str, ...] = (),
            level: int = 0,
        ) -> object:
            if name == "psutil":
                raise ImportError("No psutil")
            return original_import(name, globals_, locals_, fromlist, level)

        monkeypatch.setattr(builtins, "__import__", mock_import)
        from preonic.services.system_service import SystemService

        data = SystemService.info()
        assert "os" in data
        assert "cpu" not in data  # psutil not available

    def test_resources(self) -> None:
        from preonic.services.system_service import SystemService

        data = SystemService.resources()
        assert "cpu_percent" in data
        assert "memory" in data
        assert "disk" in data
        assert "network" in data
        assert "load_avg" in data

    def test_resources_no_psutil(self, monkeypatch: pytest.MonkeyPatch) -> None:
        import builtins

        original_import = builtins.__import__

        def mock_import(
            name: str,
            globals_: dict[str, object] | None = None,
            locals_: dict[str, object] | None = None,
            fromlist: tuple[str, ...] = (),
            level: int = 0,
        ) -> object:
            if name == "psutil":
                raise ImportError("No psutil")
            return original_import(name, globals_, locals_, fromlist, level)

        monkeypatch.setattr(builtins, "__import__", mock_import)
        from preonic.services.system_service import SystemService

        with pytest.raises(CommandError, match="psutil is required"):
            SystemService.resources()

    def test_monitor_snapshot(self) -> None:
        from preonic.services.system_service import SystemService

        snap = SystemService.monitor_snapshot()
        assert "cpu_percent" in snap
        assert "memory_percent" in snap
        assert "disk_percent" in snap
        assert "process_count" in snap
        assert snap["cpu_percent"] == 25.0
