"""Process listing, inspection, and management service."""

from __future__ import annotations

import contextlib
import datetime
import os
import time
from typing import Any

from preonic.exceptions import CommandError

__all__ = [
    "ProcessService",
]


class ProcessService:
    """List, search, filter, inspect, and manage running processes."""

    @staticmethod
    def _require_psutil() -> Any:
        try:
            import psutil
        except ImportError:
            raise CommandError(
                "psutil is required for process management. Install with: pip install psutil"
            ) from None
        return psutil

    @staticmethod
    def list_processes(sort_by: str = "cpu") -> list[dict[str, Any]]:
        psutil = ProcessService._require_psutil()

        sort_map: dict[str, str] = {
            "cpu": "cpu_percent",
            "memory": "memory_percent",
            "pid": "pid",
            "name": "name",
        }
        sort_key = sort_map.get(sort_by, "cpu_percent")

        processes: list[dict[str, Any]] = []
        for proc in psutil.process_iter(
            ["pid", "name", "status", "cpu_percent", "memory_percent", "username", "create_time"]
        ):
            try:
                info = proc.info
                started: str = ""
                if info["create_time"]:
                    started = datetime.datetime.fromtimestamp(
                        info["create_time"], tz=datetime.UTC
                    ).isoformat()
                processes.append(
                    {
                        "pid": info["pid"],
                        "name": info["name"] or "",
                        "status": info["status"] or "",
                        "cpu_percent": round(info["cpu_percent"] or 0.0, 1),
                        "memory_percent": round(info["memory_percent"] or 0.0, 1),
                        "user": info["username"] or "",
                        "started": started,
                    }
                )
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue

        processes.sort(key=lambda p: p.get(sort_key, 0) or 0, reverse=True)
        return processes

    @staticmethod
    def get_info(pid: int) -> dict[str, Any]:
        psutil = ProcessService._require_psutil()

        try:
            proc = psutil.Process(pid)
        except psutil.NoSuchProcess as e:
            raise CommandError(f"No process found with PID {pid}") from e
        except psutil.AccessDenied as e:
            raise CommandError(f"Access denied for PID {pid}") from e

        try:
            create_time = proc.create_time()
            runtime = int(time.time() - create_time) if create_time else 0
            mem_info = proc.memory_info()

            info: dict[str, Any] = {
                "pid": proc.pid,
                "name": proc.name(),
                "status": proc.status(),
                "cpu_percent": round(proc.cpu_percent(interval=0.1), 1),
                "memory_percent": round(proc.memory_percent(), 1),
                "memory_rss": mem_info.rss,
                "memory_vms": mem_info.vms,
                "user": proc.username(),
                "started": datetime.datetime.fromtimestamp(create_time, tz=datetime.UTC).isoformat()
                if create_time
                else "",
                "runtime_seconds": runtime,
                "num_threads": proc.num_threads(),
                "terminal": proc.terminal() or "",
            }

            try:
                info["exe"] = proc.exe()
            except (psutil.AccessDenied, OSError):
                info["exe"] = ""

            try:
                cmdline = proc.cmdline()
                info["command"] = " ".join(cmdline) if cmdline else ""
            except (psutil.AccessDenied, psutil.NoSuchProcess):
                info["command"] = ""

            try:
                info["cwd"] = proc.cwd()
            except (psutil.AccessDenied, psutil.NoSuchProcess, OSError):
                info["cwd"] = ""

            try:
                info["connections"] = len(proc.connections())
            except (psutil.AccessDenied, OSError):
                info["connections"] = 0

            return info
        except (psutil.NoSuchProcess, psutil.AccessDenied) as e:
            raise CommandError(str(e)) from e

    @staticmethod
    def kill_process(pid: int, *, force: bool = False) -> dict[str, Any]:
        psutil = ProcessService._require_psutil()

        try:
            proc = psutil.Process(pid)
        except psutil.NoSuchProcess as e:
            raise CommandError(f"No process found with PID {pid}") from e
        except psutil.AccessDenied as e:
            raise CommandError(f"Access denied for PID {pid}") from e

        name = proc.name()

        try:
            if force:
                proc.kill()
            else:
                proc.terminate()
        except psutil.NoSuchProcess:
            return {
                "pid": pid,
                "name": name,
                "signal": "SIGKILL" if force else "SIGTERM",
                "success": True,
            }
        except psutil.AccessDenied as e:
            raise CommandError(f"Access denied: cannot kill PID {pid} ({name})") from e

        try:
            proc.wait(timeout=5)
            success = True
        except psutil.TimeoutExpired:
            success = False

        return {
            "pid": pid,
            "name": name,
            "signal": "SIGKILL" if force else "SIGTERM",
            "success": success,
        }

    @staticmethod
    def get_tree(pid: int | None = None) -> dict[str, Any]:
        psutil = ProcessService._require_psutil()

        def _build_children(
            proc: Any, depth: int, max_depth: int, seen: set[int]
        ) -> list[dict[str, Any]]:
            if depth >= max_depth:
                return []
            children: list[dict[str, Any]] = []
            try:
                kids = proc.children(recursive=False)
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                return []
            for child in kids:
                if child.pid in seen:
                    continue
                seen.add(child.pid)
                try:
                    info: dict[str, Any] = {
                        "pid": child.pid,
                        "name": child.name(),
                        "status": child.status(),
                    }
                    try:
                        info["cpu_percent"] = round(child.cpu_percent(interval=0.0), 1)
                    except (psutil.NoSuchProcess, psutil.AccessDenied):
                        info["cpu_percent"] = 0.0
                    info["children"] = _build_children(child, depth + 1, max_depth, seen)
                    children.append(info)
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue
            return children

        if pid is not None:
            try:
                proc = psutil.Process(pid)
            except psutil.NoSuchProcess as e:
                raise CommandError(f"No process found with PID {pid}") from e
            except psutil.AccessDenied as e:
                raise CommandError(f"Access denied for PID {pid}") from e

            seen: set[int] = {pid}
            try:
                cpu = round(proc.cpu_percent(interval=0.1), 1)
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                cpu = 0.0
            return {
                "pid": proc.pid,
                "name": proc.name(),
                "status": proc.status(),
                "cpu_percent": cpu,
                "children": _build_children(proc, 0, 6, seen),
            }

        roots: list[dict[str, Any]] = []
        all_pids: set[int] = set()
        children_map: dict[int, list[int]] = {}

        for proc in psutil.process_iter(["pid", "ppid"]):
            try:
                info = proc.info
                all_pids.add(info["pid"])
                ppid = info["ppid"]
                children_map.setdefault(ppid, []).append(info["pid"])
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue

        for pid_val in sorted(all_pids):
            if pid_val not in all_pids or (pid_val in children_map and pid_val != 0):
                if os.name != "nt" and pid_val == 0:
                    continue
                if pid_val in all_pids and pid_val in children_map:
                    continue

        for proc in psutil.process_iter(["pid", "ppid", "name", "status"]):
            try:
                info = proc.info
                ppid = info["ppid"]
                if ppid not in all_pids or ppid == 0:
                    seen_tree: set[int] = {info["pid"]}
                    try:
                        cpu = round(proc.cpu_percent(interval=0.0), 1)
                    except (psutil.NoSuchProcess, psutil.AccessDenied):
                        cpu = 0.0
                    roots.append(
                        {
                            "pid": info["pid"],
                            "name": info["name"],
                            "status": info["status"],
                            "cpu_percent": cpu,
                            "children": _build_children(proc, 0, 4, seen_tree),
                        }
                    )
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue

        return {"roots": roots}

    @staticmethod
    def search(query: str) -> list[dict[str, Any]]:
        psutil = ProcessService._require_psutil()

        q = query.lower()
        results: list[dict[str, Any]] = []

        for proc in psutil.process_iter(
            ["pid", "name", "status", "cpu_percent", "memory_percent", "username"]
        ):
            try:
                info = proc.info
                name = (info["name"] or "").lower()
                cmdline = ""
                with contextlib.suppress(psutil.AccessDenied, psutil.NoSuchProcess):
                    cmdline = " ".join(proc.cmdline()).lower()

                if q not in name and q not in cmdline:
                    continue

                results.append(
                    {
                        "pid": info["pid"],
                        "name": info["name"] or "",
                        "status": info["status"] or "",
                        "cpu_percent": round(info["cpu_percent"] or 0.0, 1),
                        "memory_percent": round(info["memory_percent"] or 0.0, 1),
                        "user": info["username"] or "",
                    }
                )
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue

        results.sort(key=lambda p: p.get("cpu_percent", 0) or 0, reverse=True)
        return results
