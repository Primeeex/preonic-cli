"""Network utilities service — ping, IP, interfaces."""

from __future__ import annotations

import socket
import subprocess
from typing import Any

from preonic.exceptions import CommandError

__all__ = [
    "NetworkService",
]


class NetworkService:
    """Ping hosts, resolve IPs, inspect network interfaces."""

    @staticmethod
    def ping(
        host: str,
        count: int = 4,
        timeout: int = 5,
    ) -> dict[str, Any]:
        import platform as plat

        system = plat.system().lower()
        if system == "windows":
            cmd = ["ping", "-n", str(count), "-w", str(timeout * 1000), host]
        else:
            cmd = ["ping", "-c", str(count), "-W", str(timeout), host]

        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout + 5)
        except FileNotFoundError:
            raise CommandError("ping command not found on this system.") from None
        except subprocess.TimeoutExpired:
            return {"host": host, "error": "Timeout"}

        stats: dict[str, Any] = {
            "host": host,
            "packets_transmitted": 0,
            "packets_received": 0,
            "packet_loss": 100.0,
        }
        if system == "windows":
            import re

            for line in result.stdout.split("\n"):
                m = re.search(r"time[=<](\d+(\.\d+)?)\s*ms", line, re.IGNORECASE)
                if m:
                    stats.setdefault("rtts_ms", []).append(float(m.group(1)))
            m = re.search(r"(\d+)\s*/\s*(\d+)", result.stdout)
            if m:
                stats["packets_received"] = int(m.group(1))
                stats["packets_transmitted"] = int(m.group(2))
        else:
            for line in result.stdout.split("\n"):
                if "bytes from" in line and "time=" in line:
                    parts = line.split("time=")
                    if len(parts) > 1:
                        rtt = parts[1].split()[0].replace("ms", "")
                        import contextlib

                        with contextlib.suppress(ValueError):
                            stats.setdefault("rtts_ms", []).append(float(rtt))
                if "packets transmitted" in line:
                    parts = line.split()
                    if len(parts) >= 4:
                        try:
                            stats["packets_transmitted"] = int(parts[0])
                            stats["packets_received"] = int(parts[3])
                        except ValueError:
                            pass

        transmitted = stats.get("packets_transmitted", 0) or 1
        received = stats.get("packets_received", 0) or 0
        stats["packet_loss"] = round((transmitted - received) / transmitted * 100, 1)

        rtts = stats.get("rtts_ms", [])
        if rtts:
            stats["rtt_min_ms"] = round(min(rtts), 2)
            stats["rtt_max_ms"] = round(max(rtts), 2)
            stats["rtt_avg_ms"] = round(sum(rtts) / len(rtts), 2)
            stats["rtt_stddev_ms"] = round(
                (sum((x - sum(rtts) / len(rtts)) ** 2 for x in rtts) / len(rtts)) ** 0.5, 2
            )
        else:
            stats["error"] = "No responses received"

        stats.pop("rtts_ms", None)

        return stats

    @staticmethod
    def local_ip() -> str:
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.settimeout(1)
            s.connect(("8.8.8.8", 80))
            ip: str = s.getsockname()[0]
            s.close()
            return ip
        except OSError:
            return "127.0.0.1"

    @staticmethod
    def public_ip() -> str | None:
        try:
            import urllib.error
            import urllib.request

            req = urllib.request.Request(
                "https://api.ipify.org", headers={"User-Agent": "curl/8.0"}
            )
            with urllib.request.urlopen(req, timeout=5) as resp:
                result: str = resp.read().decode("utf-8").strip()
                return result
        except (urllib.error.URLError, OSError, ImportError):
            return None

    @staticmethod
    def default_gateway() -> str | None:
        try:
            import subprocess

            result = subprocess.run(
                ["ip", "route", "show", "default"], capture_output=True, text=True, timeout=5
            )
            if result.returncode == 0:
                parts = result.stdout.split()
                if len(parts) >= 3:
                    return parts[2]
        except (FileNotFoundError, subprocess.TimeoutExpired, OSError):
            pass
        return None

    @staticmethod
    def dns_servers() -> list[str]:
        servers: list[str] = []
        try:
            with open("/etc/resolv.conf") as f:
                for line in f:
                    if line.startswith("nameserver"):
                        parts = line.split()
                        if len(parts) >= 2:
                            servers.append(parts[1])
        except (FileNotFoundError, OSError):
            pass
        return servers

    @staticmethod
    def interfaces() -> list[dict[str, Any]]:
        try:
            import psutil
        except ImportError:
            raise CommandError(
                "psutil is required for network interfaces. Install with: pip install psutil"
            ) from None

        result: list[dict[str, Any]] = []
        addrs = psutil.net_if_addrs()
        stats = psutil.net_if_stats()

        for name in sorted(addrs):
            addr_list = addrs[name]
            stat = stats.get(name)
            ipv4 = ""
            ipv6 = ""
            mac = ""
            for addr in addr_list:
                if addr.family == socket.AF_INET:
                    ipv4 = addr.address
                elif addr.family == socket.AF_INET6:
                    ipv6 = addr.address
                elif addr.family == psutil.AF_LINK:
                    mac = addr.address

            result.append(
                {
                    "name": name,
                    "ipv4": ipv4,
                    "ipv6": ipv6,
                    "mac": mac,
                    "is_up": stat.isup if stat else False,
                    "speed_mbps": stat.speed if stat and stat.speed > 0 else None,
                    "mtu": stat.mtu if stat else None,
                }
            )

        return result
