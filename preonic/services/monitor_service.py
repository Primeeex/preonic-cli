"""System monitoring service — CPU, memory, disk, and network metrics."""

from __future__ import annotations

import os
import time
from typing import Any

from preonic.exceptions import CommandError

__all__ = [
    "MonitorService",
]


def _require_psutil() -> Any:
    """Import and return psutil, raising CommandError if unavailable."""
    try:
        import psutil as _psutil

        return _psutil
    except ImportError:
        raise CommandError(
            "psutil is required for system monitoring. Install with: pip install psutil"
        ) from None


def _fmt_bytes(n: float) -> str:
    """Format a byte count into a human-readable string."""
    for unit in ("B", "KiB", "MiB", "GiB", "TiB"):
        if abs(n) < 1024:
            return f"{n:.1f} {unit}" if unit != "B" else f"{n} B"
        n /= 1024
    return f"{n:.1f} PiB"


class MonitorService:
    """Collect real-time system metrics using psutil."""

    @staticmethod
    def get_system_snapshot() -> dict[str, Any]:
        """Return a full system snapshot with CPU, memory, disk, network, and top processes."""
        psutil = _require_psutil()

        cpu_pct = psutil.cpu_percent(interval=0.1)
        mem = psutil.virtual_memory()
        disk = psutil.disk_usage("/")
        net = psutil.net_io_counters()
        load = [round(x, 2) for x in os.getloadavg()]

        top_procs: list[dict[str, Any]] = []
        for proc in psutil.process_iter(["pid", "name", "cpu_percent", "memory_percent"]):
            try:
                info = proc.info
                top_procs.append(
                    {
                        "pid": info["pid"],
                        "name": info["name"] or "",
                        "cpu_percent": round(info["cpu_percent"] or 0, 1),
                        "memory_percent": round(info["memory_percent"] or 0, 1),
                    }
                )
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
        top_procs.sort(key=lambda p: p["cpu_percent"], reverse=True)
        top_procs = top_procs[:10]

        return {
            "timestamp": time.time(),
            "cpu_percent": cpu_pct,
            "memory": {
                "total_bytes": mem.total,
                "used_bytes": mem.used,
                "available_bytes": mem.available,
                "percent": mem.percent,
            },
            "disk": {
                "total_bytes": disk.total,
                "used_bytes": disk.used,
                "free_bytes": disk.free,
                "percent": disk.percent,
            },
            "network": {
                "bytes_sent": net.bytes_sent,
                "bytes_recv": net.bytes_recv,
                "packets_sent": net.packets_sent,
                "packets_recv": net.packets_recv,
            },
            "load_average": load,
            "process_count": len(psutil.pids()),
            "uptime_seconds": int(time.time() - psutil.boot_time()),
            "top_processes": top_procs,
        }

    @staticmethod
    def get_cpu_info() -> dict[str, Any]:
        """Return per-core usage, load average, and frequency data."""
        psutil = _require_psutil()

        per_core = psutil.cpu_percent(interval=0.1, percpu=True)
        load = [round(x, 2) for x in os.getloadavg()]
        freq = psutil.cpu_freq()

        return {
            "overall_percent": psutil.cpu_percent(interval=0),
            "per_core_percent": per_core,
            "core_count": {
                "physical": psutil.cpu_count(logical=False) or 0,
                "logical": psutil.cpu_count(logical=True) or 0,
            },
            "load_average": load,
            "frequency_mhz": {
                "current": round(freq.current, 2) if freq else 0,
                "min": round(freq.min, 2) if freq else 0,
                "max": round(freq.max, 2) if freq else 0,
            },
        }

    @staticmethod
    def get_memory_info() -> dict[str, Any]:
        """Return detailed memory and swap usage."""
        psutil = _require_psutil()

        mem = psutil.virtual_memory()
        swap = psutil.swap_memory()

        return {
            "virtual": {
                "total_bytes": mem.total,
                "used_bytes": mem.used,
                "free_bytes": mem.free,
                "available_bytes": mem.available,
                "cached_bytes": getattr(mem, "cached", 0),
                "buffers_bytes": getattr(mem, "buffers", 0),
                "percent": mem.percent,
            },
            "swap": {
                "total_bytes": swap.total,
                "used_bytes": swap.used,
                "free_bytes": swap.free,
                "percent": swap.percent,
            },
        }

    @staticmethod
    def get_disk_info() -> dict[str, Any]:
        """Return usage for all mounted partitions."""
        psutil = _require_psutil()

        partitions: list[dict[str, Any]] = []
        seen: set[str] = set()
        for part in psutil.disk_partitions(all=False):
            if part.mountpoint in seen:
                continue
            seen.add(part.mountpoint)
            try:
                usage = psutil.disk_usage(part.mountpoint)
                partitions.append(
                    {
                        "device": part.device,
                        "mountpoint": part.mountpoint,
                        "fstype": part.fstype,
                        "total_bytes": usage.total,
                        "used_bytes": usage.used,
                        "free_bytes": usage.free,
                        "percent": usage.percent,
                    }
                )
            except (PermissionError, OSError):
                continue

        return {"partitions": partitions}

    @staticmethod
    def get_network_info() -> dict[str, Any]:
        """Return network I/O counters, connections count, and interfaces."""
        psutil = _require_psutil()

        io = psutil.net_io_counters()
        connections = psutil.net_connections(kind="inet")

        interfaces: list[dict[str, Any]] = []
        for name, addrs in psutil.net_if_addrs().items():
            ipv4 = ""
            for addr in addrs:
                if addr.family.name == "AF_INET":
                    ipv4 = addr.address or ""
                    break
            interfaces.append({"name": name, "ipv4": ipv4})

        return {
            "bytes_sent": io.bytes_sent,
            "bytes_recv": io.bytes_recv,
            "packets_sent": io.packets_sent,
            "packets_recv": io.packets_recv,
            "connections_count": len(connections),
            "interfaces": interfaces,
        }
