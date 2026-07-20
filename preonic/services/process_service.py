"""Process listing and inspection service."""

from __future__ import annotations

from typing import Any

from preonic.exceptions import CommandError

__all__ = [
    "ProcessService",
]


class ProcessService:
    """List, search, filter, and inspect running processes."""

    @staticmethod
    def list_processes(
        search: str | None = None,
        sort_by: str = "cpu",
        reverse: bool = True,
    ) -> list[dict[str, Any]]:
        try:
            import psutil
        except ImportError:
            raise CommandError(
                "psutil is required for process listing. Install with: pip install psutil"
            ) from None

        processes: list[dict[str, Any]] = []
        for proc in psutil.process_iter(
            ["pid", "name", "cpu_percent", "memory_percent", "create_time", "username", "status"]
        ):
            try:
                pinfo = proc.info
                if search and search.lower() not in (pinfo["name"] or "").lower():
                    continue
                runtime = 0
                if pinfo["create_time"]:
                    import time

                    runtime = int(time.time() - pinfo["create_time"])
                processes.append(
                    {
                        "pid": pinfo["pid"],
                        "name": pinfo["name"] or "",
                        "cpu_percent": round(pinfo["cpu_percent"] or 0, 1),
                        "memory_percent": round(pinfo["memory_percent"] or 0, 1),
                        "runtime_seconds": runtime,
                        "username": pinfo["username"] or "",
                        "status": pinfo["status"] or "",
                    }
                )
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue

        sort_keys: dict[str, str] = {
            "pid": "pid",
            "name": "name",
            "cpu": "cpu_percent",
            "memory": "memory_percent",
            "runtime": "runtime_seconds",
        }
        key = sort_keys.get(sort_by, "cpu_percent")
        processes.sort(key=lambda p: p.get(key, 0) or 0, reverse=reverse)

        return processes

    @staticmethod
    def get_process(pid: int) -> dict[str, Any]:
        try:
            import psutil
        except ImportError:
            raise CommandError(
                "psutil is required for process inspection. Install with: pip install psutil"
            ) from None

        try:
            proc = psutil.Process(pid)
            import time

            create_time = proc.create_time()
            return {
                "pid": proc.pid,
                "name": proc.name(),
                "exe": proc.exe(),
                "status": proc.status(),
                "cpu_percent": round(proc.cpu_percent(interval=0.1), 1),
                "memory_percent": round(proc.memory_percent(), 1),
                "memory_rss_bytes": proc.memory_info().rss,
                "runtime_seconds": int(time.time() - create_time),
                "username": proc.username(),
                "num_threads": proc.num_threads(),
                "connections": len(proc.connections()),
            }
        except ImportError:
            raise
        except (psutil.NoSuchProcess, psutil.AccessDenied) as e:
            raise CommandError(str(e)) from e
