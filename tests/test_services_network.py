"""Tests for NetworkService."""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

if TYPE_CHECKING:
    from pytest import MonkeyPatch


class TestNetworkService:
    def test_local_ip(self) -> None:
        from preonic.services.network_service import NetworkService

        ip = NetworkService.local_ip()
        assert isinstance(ip, str)

    def test_ping_timeout(self, monkeypatch: MonkeyPatch) -> None:
        import subprocess

        def mock_run(cmd, **kwargs):
            class Result:
                returncode = 0
                stdout = "PING google.com (142.250.80.46) 56(84) bytes of data.\n64 bytes from 142.250.80.46: icmp_seq=1 ttl=118 time=12.3 ms\n\n--- google.com ping statistics ---\n4 packets transmitted, 4 received, 0% packet loss, time 3004ms\nrtt min/avg/max/mdev = 12.3/14.5/16.7/1.8 ms"
                stderr = ""

            return Result()

        monkeypatch.setattr(subprocess, "run", mock_run)
        from preonic.services.network_service import NetworkService

        result = NetworkService.ping("google.com")
        assert result["host"] == "google.com"
        assert result["packets_transmitted"] == 4
        assert result["packets_received"] == 4
        assert result["packet_loss"] == 0.0
        assert "rtt_min_ms" in result
        assert "rtt_max_ms" in result

    def test_ping_packet_loss(self, monkeypatch: MonkeyPatch) -> None:
        import subprocess

        def mock_run(cmd, **kwargs):
            class Result:
                returncode = 1
                stdout = "PING example.com (93.184.216.34) 56(84) bytes of data.\n\n--- example.com ping statistics ---\n4 packets transmitted, 0 received, 100% packet loss, time 3004ms"
                stderr = ""

            return Result()

        monkeypatch.setattr(subprocess, "run", mock_run)
        from preonic.services.network_service import NetworkService

        result = NetworkService.ping("example.com")
        assert result["packet_loss"] == 100.0
        assert "error" in result

    def test_ping_no_command(self, monkeypatch: MonkeyPatch) -> None:
        import subprocess

        def mock_run(cmd, **kwargs):
            raise FileNotFoundError("No such file")

        monkeypatch.setattr(subprocess, "run", mock_run)
        from preonic.exceptions import CommandError
        from preonic.services.network_service import NetworkService

        with pytest.raises(CommandError, match="ping command not found"):
            NetworkService.ping("localhost")

    def test_dns_servers(self, monkeypatch: MonkeyPatch) -> None:
        def mock_open(*args, **kwargs):
            class FakeFile:
                def __init__(self) -> None:
                    self.lines = ["nameserver 8.8.8.8\n", "nameserver 8.8.4.4\n"]
                    self.idx = 0

                def __enter__(self) -> FakeFile:
                    return self

                def __exit__(self, *args) -> None:
                    pass

                def __iter__(self) -> FakeFile:
                    return self

                def __next__(self) -> str:
                    if self.idx >= len(self.lines):
                        raise StopIteration
                    val = self.lines[self.idx]
                    self.idx += 1
                    return val

            return FakeFile()

        monkeypatch.setattr("builtins.open", mock_open)
        from preonic.services.network_service import NetworkService

        servers = NetworkService.dns_servers()
        assert "8.8.8.8" in servers
        assert "8.8.4.4" in servers

    def test_default_gateway(self, monkeypatch: MonkeyPatch) -> None:
        import subprocess

        def mock_run(cmd, **kwargs):
            class Result:
                returncode = 0
                stdout = "default via 192.168.1.1 dev eth0\n"
                stderr = ""

            return Result()

        monkeypatch.setattr(subprocess, "run", mock_run)
        from preonic.services.network_service import NetworkService

        gw = NetworkService.default_gateway()
        assert gw == "192.168.1.1"

    def test_interfaces(self, monkeypatch: MonkeyPatch) -> None:
        class FakeAddr:
            family = 2  # AF_INET
            address = "192.168.1.2"
            netmask = "255.255.255.0"
            broadast = "192.168.1.255"

        class FakeAddr6:
            family = 10  # AF_INET6
            address = "fe80::1"
            netmask = "64"

        class FakeAddrLink:
            family = 18  # AF_LINK (psutil constant)
            address = "00:11:22:33:44:55"
            netmask = ""

        class FakeStats:
            isup = True
            speed = 1000
            mtu = 1500

        class FakePsutil:
            @staticmethod
            def net_if_addrs():
                return {"eth0": [FakeAddr(), FakeAddr6(), FakeAddrLink()]}

            @staticmethod
            def net_if_stats():
                return {"eth0": FakeStats()}

            AF_LINK = 18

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
                return FakePsutil()
            return original_import(name, globals_, locals_, fromlist, level)

        monkeypatch.setattr(builtins, "__import__", mock_import)
        from preonic.services.network_service import NetworkService

        ifaces = NetworkService.interfaces()
        assert len(ifaces) >= 1
        assert ifaces[0]["name"] == "eth0"
        assert ifaces[0]["ipv4"] == "192.168.1.2"
        assert ifaces[0]["is_up"] is True

    def test_interfaces_no_psutil(self, monkeypatch: MonkeyPatch) -> None:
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
        from preonic.exceptions import CommandError
        from preonic.services.network_service import NetworkService

        with pytest.raises(CommandError, match="psutil is required"):
            NetworkService.interfaces()
