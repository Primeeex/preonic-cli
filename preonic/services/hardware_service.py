"""Hardware detection service."""

from __future__ import annotations

from typing import Any

__all__ = [
    "HardwareService",
]


class HardwareService:
    """Detect and report hardware information."""

    @staticmethod
    def info() -> dict[str, Any]:
        data: dict[str, Any] = {}
        try:
            import psutil
        except ImportError:
            return data

        cpu_freq = psutil.cpu_freq()
        data["cpu"] = {
            "physical_cores": psutil.cpu_count(logical=False) or 0,
            "logical_cores": psutil.cpu_count(logical=True) or 0,
            "max_frequency_mhz": round(cpu_freq.max, 2) if cpu_freq else 0,
            "min_frequency_mhz": round(cpu_freq.min, 2) if cpu_freq else 0,
            "current_frequency_mhz": round(cpu_freq.current, 2) if cpu_freq else 0,
        }

        mem = psutil.virtual_memory()
        data["ram"] = {
            "total_bytes": mem.total,
            "available_bytes": mem.available,
            "used_bytes": mem.used,
        }

        data["storage"] = []
        for part in psutil.disk_partitions():
            try:
                usage = psutil.disk_usage(part.mountpoint)
                data["storage"].append(
                    {
                        "device": part.device,
                        "mountpoint": part.mountpoint,
                        "fstype": part.fstype,
                        "total_bytes": usage.total,
                    }
                )
            except PermissionError:
                continue

        data["swap"] = {
            "total_bytes": psutil.swap_memory().total,
        }

        try:
            import subprocess

            result = subprocess.run(
                [
                    "nvidia-smi",
                    "--query-gpu=name,memory.total,driver_version",
                    "--format=csv,noheader",
                ],
                capture_output=True,
                text=True,
                timeout=5,
            )
            if result.returncode == 0:
                gpus = []
                for line in result.stdout.strip().split("\n"):
                    parts = [p.strip() for p in line.split(", ")]
                    entry: dict[str, str] = {"model": parts[0] if len(parts) > 0 else "Unknown"}
                    if len(parts) > 1:
                        entry["memory"] = parts[1]
                    if len(parts) > 2:
                        entry["driver"] = parts[2]
                    gpus.append(entry)
                data["gpu"] = gpus
        except (FileNotFoundError, subprocess.TimeoutExpired, OSError):
            pass

        return data
