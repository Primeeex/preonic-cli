"""System information and monitoring service."""

from __future__ import annotations

import os
import platform
import time
from typing import Any

from preonic.exceptions import CommandError

__all__ = [
    "SystemService",
]


class SystemService:
    """Retrieve system information, resource usage, and live monitoring data."""

    @staticmethod
    def info() -> dict[str, Any]:
        data: dict[str, Any] = {
            "os": {
                "system": platform.system(),
                "release": platform.release(),
                "version": platform.version(),
                "architecture": platform.machine(),
            },
            "kernel": platform.release(),
            "hostname": platform.node(),
            "python": {
                "version": platform.python_version(),
                "implementation": platform.python_implementation(),
                "compiler": platform.python_compiler(),
            },
        }

        try:
            import psutil
        except ImportError:
            return data

        boot_time = psutil.boot_time()
        data["uptime_seconds"] = int(time.time() - boot_time)

        cpu_freq = psutil.cpu_freq()
        data["cpu"] = {
            "model": platform.processor() or "Unknown",
            "physical_cores": psutil.cpu_count(logical=False) or 0,
            "logical_cores": psutil.cpu_count(logical=True) or 0,
            "usage_percent": psutil.cpu_percent(interval=0.1),
            "frequency_mhz": round(cpu_freq.current, 2) if cpu_freq else 0,
        }

        mem = psutil.virtual_memory()
        data["memory"] = {
            "total_bytes": mem.total,
            "available_bytes": mem.available,
            "used_bytes": mem.used,
            "percent": mem.percent,
        }

        swap = psutil.swap_memory()
        data["swap"] = {
            "total_bytes": swap.total,
            "used_bytes": swap.used,
            "free_bytes": swap.free,
            "percent": swap.percent,
        }

        data["disks"] = []
        for part in psutil.disk_partitions():
            try:
                usage = psutil.disk_usage(part.mountpoint)
                data["disks"].append(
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
            except PermissionError:
                continue

        data["network_interfaces"] = []
        for name, addrs in psutil.net_if_addrs().items():
            for addr in addrs:
                if addr.family == 2:  # AF_INET
                    data["network_interfaces"].append(
                        {
                            "name": name,
                            "ip": addr.address,
                            "netmask": addr.netmask or "",
                        }
                    )

        try:
            import subprocess

            result = subprocess.run(
                ["nvidia-smi", "--query-gpu=name,memory.total", "--format=csv,noheader"],
                capture_output=True,
                text=True,
                timeout=5,
            )
            if result.returncode == 0:
                gpus = []
                for line in result.stdout.strip().split("\n"):
                    parts = line.split(", ")
                    if len(parts) >= 1:
                        gpus.append(
                            {"model": parts[0], "memory": parts[1] if len(parts) > 1 else ""}
                        )
                data["gpu"] = gpus
        except (FileNotFoundError, subprocess.TimeoutExpired, OSError):
            pass

        try:
            import psutil

            if hasattr(psutil, "sensors_battery"):
                battery = psutil.sensors_battery()
                if battery:
                    data["battery"] = {
                        "percent": battery.percent,
                        "power_plugged": battery.power_plugged,
                        "seconds_left": battery.secsleft if battery.secsleft != -1 else None,
                    }
        except (ImportError, AttributeError):
            pass

        return data

    @staticmethod
    def resources() -> dict[str, Any]:
        try:
            import psutil
        except ImportError:
            raise CommandError(
                "psutil is required for system monitoring. Install with: pip install psutil"
            ) from None

        return {
            "cpu_percent": psutil.cpu_percent(interval=0.1),
            "cpu_per_core": psutil.cpu_percent(interval=0.1, percpu=True),
            "memory": {
                "total_bytes": psutil.virtual_memory().total,
                "available_bytes": psutil.virtual_memory().available,
                "percent": psutil.virtual_memory().percent,
            },
            "swap": {
                "total_bytes": psutil.swap_memory().total,
                "used_bytes": psutil.swap_memory().used,
                "percent": psutil.swap_memory().percent,
            },
            "disk": {
                "total_bytes": psutil.disk_usage("/").total,
                "used_bytes": psutil.disk_usage("/").used,
                "free_bytes": psutil.disk_usage("/").free,
                "percent": psutil.disk_usage("/").percent,
            },
            "network": {
                "bytes_sent": psutil.net_io_counters().bytes_sent,
                "bytes_recv": psutil.net_io_counters().bytes_recv,
                "packets_sent": psutil.net_io_counters().packets_sent,
                "packets_recv": psutil.net_io_counters().packets_recv,
            },
            "load_avg": [round(x, 2) for x in os.getloadavg()],
        }

    @staticmethod
    def monitor_snapshot() -> dict[str, Any]:
        try:
            import psutil
        except ImportError:
            raise CommandError(
                "psutil is required for system monitoring. Install with: pip install psutil"
            ) from None

        return {
            "cpu_percent": psutil.cpu_percent(interval=0.1),
            "memory_percent": psutil.virtual_memory().percent,
            "disk_percent": psutil.disk_usage("/").percent,
            "load_avg": [round(x, 2) for x in os.getloadavg()],
            "process_count": len(psutil.pids()),
            "uptime_seconds": int(time.time() - psutil.boot_time()),
            "network_sent_mb": round(psutil.net_io_counters().bytes_sent / 1048576, 2),
            "network_recv_mb": round(psutil.net_io_counters().bytes_recv / 1048576, 2),
        }
