"""Tests for ProcessService."""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from preonic.exceptions import CommandError

if TYPE_CHECKING:
    from collections.abc import Generator


@pytest.fixture(autouse=True)
def _mock_psutil(monkeypatch: pytest.MonkeyPatch) -> Generator[None, None, None]:
    import builtins

    class FakeProcess:
        def __init__(self, pid: int, name: str) -> None:
            self.pid = pid
            self._name = name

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

        def memory_info(self):
            class MI:
                rss = 1048576
            return MI()

        def create_time(self) -> float:
            return 1000000.0

        def username(self) -> str:
            return "root"

        def num_threads(self) -> int:
            return 1

        def connections(self) -> list:
            return []

    class FakePsutil:
        class NoSuchProcess(Exception):
            pass

        class AccessDenied(Exception):
            pass

        @staticmethod
        def process_iter(attrs: list[str] | None = None):
            return [
                FakeProcess(1, "init"),
                FakeProcess(2, "kthreadd"),
                FakeProcess(3, "python"),
            ]

        @staticmethod
        def Process(pid: int):
            for p in [FakeProcess(1, "init"), FakeProcess(2, "kthreadd"), FakeProcess(3, "python")]:
                if p.pid == pid:
                    return p
            raise FakePsutil.NoSuchProcess("No such process")

    original_import = builtins.__import__

    def mock_import(name: str, *args: object, **kwargs: object) -> object:
        if name == "psutil":
            return FakePsutil
        return original_import(name, *args, **kwargs)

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

        procs = ProcessService.list_processes(search="python")
        assert all("python" in p["name"].lower() for p in procs)

    def test_list_processes_no_result(self) -> None:
        from preonic.services.process_service import ProcessService

        procs = ProcessService.list_processes(search="nonexistent")
        assert len(procs) == 0

    def test_get_process(self) -> None:
        from preonic.services.process_service import ProcessService

        proc = ProcessService.get_process(1)
        assert proc["pid"] == 1
        assert proc["name"] == "init"
        assert "runtime_seconds" in proc
        assert "num_threads" in proc

    def test_get_process_not_found(self) -> None:
        from preonic.services.process_service import ProcessService

        with pytest.raises(Exception):
            ProcessService.get_process(999)

    def test_no_psutil(self, monkeypatch: pytest.MonkeyPatch) -> None:
        import builtins
        original_import = builtins.__import__

        def mock_import(name, *args, **kwargs):
            if name == "psutil":
                raise ImportError("No psutil")
            return original_import(name, *args, **kwargs)

        monkeypatch.setattr(builtins, "__import__", mock_import)
        from preonic.services.process_service import ProcessService

        with pytest.raises(CommandError, match="psutil is required"):
            ProcessService.list_processes()
