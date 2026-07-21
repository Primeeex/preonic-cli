"""Tests for PortScannerService."""

from __future__ import annotations

import pytest

from preonic.exceptions import CommandError
from preonic.services.port_scanner_service import PortScannerService


class TestPortScannerService:
    def test_scan_port_open(self, monkeypatch: pytest.MonkeyPatch) -> None:
        import socket

        class FakeSocket:
            def __init__(self, *args: object, **kwargs: object) -> None:
                pass

            def __enter__(self) -> FakeSocket:
                return self

            def __exit__(self, *args: object) -> None:
                pass

            def settimeout(self, timeout: float) -> None:
                pass

            def connect_ex(self, addr: tuple[str, int]) -> int:
                return 0 if addr[1] == 80 else 1

            def close(self) -> None:
                pass

        monkeypatch.setattr(socket, "socket", lambda *a, **kw: FakeSocket())
        results = PortScannerService.scan("example.com", [80, 443])
        assert len(results) == 2
        assert results[0]["port"] == 80
        assert results[0]["state"] == "open"
        assert results[1]["state"] == "closed"

    def test_scan_range(self) -> None:
        results = PortScannerService.scan_range("127.0.0.1", 1, 5)
        assert len(results) == 5

    def test_scan_range_invalid(self) -> None:
        with pytest.raises(CommandError, match="Invalid port range"):
            PortScannerService.scan_range("127.0.0.1", 70000, 80000)

    def test_common_ports(self) -> None:
        ports = PortScannerService.common_ports()
        assert ports[22] == "SSH"
        assert ports[80] == "HTTP"
        assert ports[443] == "HTTPS"

    def test_scan_connection_error(self, monkeypatch: pytest.MonkeyPatch) -> None:
        import socket

        class FakeSocket:
            def __init__(self, *args: object, **kwargs: object) -> None:
                pass

            def __enter__(self) -> FakeSocket:
                return self

            def __exit__(self, *args: object) -> None:
                pass

            def settimeout(self, timeout: float) -> None:
                pass

            def connect_ex(self, addr: tuple[str, int]) -> int:
                raise socket.gaierror("Name or service not known")

            def close(self) -> None:
                pass

        monkeypatch.setattr(socket, "socket", lambda *a, **kw: FakeSocket())
        with pytest.raises(CommandError, match="Connection error"):
            PortScannerService.scan("invalid.host.local", [80])
