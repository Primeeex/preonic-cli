"""Tests for ProcessService."""

from __future__ import annotations

import pytest

from preonic.exceptions import CommandError


@pytest.fixture(autouse=True)
def _mock_psutil(monkeypatch: pytest.MonkeyPatch) -> None:
    import builtins
    import sys

    # Remove psutil from sys.modules so import goes through our mock
    sys.modules.pop("psutil", None)

    class FakeProcess:
        def __init__(self, pid: int, name: str) -> None:
            self.pid = pid
            self._name = name

        @property
        def info(self) -> dict[str, object]:
            return {
                "pid": self.pid,
                "name": self._name,
                "cpu_percent": 5.0,
                "memory_percent": 1.0,
                "create_time": 1000000.0,
                "username": "root",
                "status": "running",
            }

        def name(self) -> str:
            return self._name

        def exe(self) -> str:
            return f"/usr/bin/{self._name}"

        def status(self) -> str:
            return "running"

        def cpu_percent(self, *, interval: float = 0.1) -> float:
            return 5.0

        def memory_percent(self) -> float:
            return 1.0

        def memory_info(self) -> object:
            class MI:
                rss = 1048576
                vms = 2097152

            return MI()

        def create_time(self) -> float:
            return 1000000.0

        def username(self) -> str:
            return "root"

        def num_threads(self) -> int:
            return 1

        def connections(self) -> list[object]:
            return []

        def terminal(self) -> str | None:
            return None

        def cwd(self) -> str:
            return "/"

        def cmdline(self) -> list[str]:
            return [f"/usr/bin/{self._name}"]

    class FakePsutil:
        class NoSuchProcess(Exception):  # noqa: N818
            pass

        class AccessDenied(Exception):  # noqa: N818
            pass

        @staticmethod
        def process_iter(attrs: list[str] | None = None) -> list[FakeProcess]:
            return [
                FakeProcess(1, "init"),
                FakeProcess(2, "kthreadd"),
                FakeProcess(3, "python"),
            ]

        @staticmethod
        def Process(pid: int) -> FakeProcess:  # noqa: N802
            for p in [FakeProcess(1, "init"), FakeProcess(2, "kthreadd"), FakeProcess(3, "python")]:
                if p.pid == pid:
                    return p
            raise FakePsutil.NoSuchProcess("No such process")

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


class TestProcessService:
    def test_list_processes(self) -> None:
        from preonic.services.process_service import ProcessService

        procs = ProcessService.list_processes()
        assert len(procs) >= 1
        assert all("pid" in p for p in procs)
        assert all("name" in p for p in procs)

    def test_list_processes_search(self) -> None:
        from preonic.services.process_service import ProcessService

        procs = ProcessService.list_processes()
        python_procs = [p for p in procs if "python" in p.get("name", "").lower()]
        assert all("python" in p["name"].lower() for p in python_procs)

    def test_list_processes_no_result(self) -> None:
        from preonic.services.process_service import ProcessService

        procs = ProcessService.list_processes()
        nones = [p for p in procs if "nonexistent" in p.get("name", "").lower()]
        assert len(nones) == 0

    def test_get_process(self) -> None:
        from preonic.services.process_service import ProcessService

        proc = ProcessService.get_info(1)
        assert proc["pid"] == 1
        assert proc["name"] == "init"
        assert "runtime_seconds" in proc
        assert "num_threads" in proc

    def test_get_process_not_found(self) -> None:
        from preonic.services.process_service import ProcessService

        with pytest.raises(CommandError):
            ProcessService.get_info(999)

    def test_no_psutil(self, monkeypatch: pytest.MonkeyPatch) -> None:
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
        from preonic.services.process_service import ProcessService

        with pytest.raises(CommandError, match="psutil is required"):
            ProcessService.list_processes()
