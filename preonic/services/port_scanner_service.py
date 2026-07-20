"""Port scanning service."""

from __future__ import annotations

import socket
from typing import Any

from preonic.exceptions import CommandError

__all__ = [
    "PortScannerService",
]

_COMMON_PORTS: dict[int, str] = {
    21: "FTP",
    22: "SSH",
    23: "Telnet",
    25: "SMTP",
    53: "DNS",
    80: "HTTP",
    110: "POP3",
    143: "IMAP",
    443: "HTTPS",
    445: "SMB",
    993: "IMAPS",
    995: "POP3S",
    1433: "MSSQL",
    1521: "Oracle",
    2049: "NFS",
    3306: "MySQL",
    3389: "RDP",
    5432: "PostgreSQL",
    5900: "VNC",
    6379: "Redis",
    8080: "HTTP-Alt",
    8443: "HTTPS-Alt",
    27017: "MongoDB",
}


class PortScannerService:
    """Scan TCP ports on a host."""

    @staticmethod
    def scan(
        host: str,
        ports: list[int],
        timeout: float = 2.0,
    ) -> list[dict[str, Any]]:
        results: list[dict[str, Any]] = []
        for port in ports:
            try:
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.settimeout(timeout)
                result = sock.connect_ex((host, port))
                sock.close()
                is_open = result == 0
                service = _COMMON_PORTS.get(port, "")
                results.append(
                    {
                        "port": port,
                        "state": "open" if is_open else "closed",
                        "service": service,
                    }
                )
            except (socket.gaierror, OSError) as e:
                raise CommandError(f"Connection error: {e}") from e
        return results

    @staticmethod
    def scan_range(
        host: str,
        start_port: int = 1,
        end_port: int = 1024,
        timeout: float = 2.0,
    ) -> list[dict[str, Any]]:
        if start_port < 1 or end_port > 65535 or start_port > end_port:
            raise CommandError("Invalid port range. Use 1-65535.")
        ports = list(range(start_port, end_port + 1))
        return PortScannerService.scan(host, ports, timeout=timeout)

    @staticmethod
    def common_ports() -> dict[int, str]:
        return dict(_COMMON_PORTS)
