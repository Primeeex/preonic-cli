"""Tests for DNSService."""

from __future__ import annotations

import sys
from typing import TYPE_CHECKING

import pytest

from preonic.exceptions import CommandError
from preonic.services.dns_service import DNSService

if TYPE_CHECKING:
    import pytest


class TestDNSService:
    def test_lookup_a(self) -> None:
        records = DNSService.lookup("localhost", "A")
        assert len(records) >= 1
        assert records[0]["type"] == "A"
        assert records[0]["value"] == "127.0.0.1"

    def test_lookup_aaaa(self) -> None:
        records = DNSService.lookup("localhost", "AAAA")
        assert isinstance(records, list)

    def test_lookup_unsupported_type(self) -> None:
        with pytest.raises(CommandError, match="Unsupported record type"):
            DNSService.lookup("example.com", "UNKNOWN")

    def test_lookup_nxdomain(self) -> None:
        with pytest.raises(CommandError, match="DNS lookup failed"):
            DNSService.lookup("nonexistent-domain-xyz123.com", "A")

    def test_reverse_lookup(self) -> None:
        hostname = DNSService.reverse_lookup("127.0.0.1")
        assert hostname is not None

    def test_reverse_lookup_not_found(self, monkeypatch: pytest.MonkeyPatch) -> None:
        import socket

        def mock_gethostbyaddr(ip: str) -> tuple[str, list[str], list[str]]:  # type: ignore[return]
            raise socket.herror("Host not found")

        monkeypatch.setattr(socket, "gethostbyaddr", mock_gethostbyaddr)
        hostname = DNSService.reverse_lookup("192.0.2.1")
        assert hostname is None

    def test_lookup_with_dns_lib_mx(self, monkeypatch: pytest.MonkeyPatch) -> None:
        """Test MX lookup with mocked dnspython."""

        class FakeMX:
            exchange = "mail.example.com."
            preference = 10

        class FakeResolverClass:
            @staticmethod
            def resolve(hostname: str, record_type: str) -> list:
                if record_type == "MX":
                    return [FakeMX()]
                raise Exception("Unexpected record type")

        class FakeException:
            class DNSException(Exception):
                pass
            class NoAnswer(DNSException):
                pass
            class NXDOMAIN(DNSException):
                pass

        class FakeDns:
            resolver = FakeResolverClass
            exception = FakeException

        monkeypatch.setitem(sys.modules, "dns", FakeDns)
        monkeypatch.setitem(sys.modules, "dns.resolver", FakeResolverClass)
        monkeypatch.setitem(sys.modules, "dns.exception", FakeException)

        records = DNSService.lookup("example.com", "MX")
        assert len(records) >= 1
        assert records[0]["type"] == "MX"
        assert "mail.example.com" in records[0]["value"]

    def test_supported_record_types(self) -> None:
        types = DNSService.supported_record_types()
        assert "A" in types
        assert "AAAA" in types
        assert "MX" in types
        assert "TXT" in types
