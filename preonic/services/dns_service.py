"""DNS lookup service."""

from __future__ import annotations

import socket
from typing import Any

from preonic.exceptions import CommandError

__all__ = [
    "DNSService",
]

_DNS_RECORD_TYPES = ["A", "AAAA", "CNAME", "MX", "TXT", "NS", "SOA"]


class DNSService:
    """Perform DNS lookups for various record types."""

    @staticmethod
    def lookup(hostname: str, record_type: str = "A") -> list[dict[str, Any]]:
        record_type = record_type.upper()
        if record_type not in _DNS_RECORD_TYPES:
            raise CommandError(
                f"Unsupported record type: {record_type}. Supported: {', '.join(_DNS_RECORD_TYPES)}"
            )

        if record_type in ("A", "AAAA"):
            family = socket.AF_INET6 if record_type == "AAAA" else socket.AF_INET
            try:
                results = socket.getaddrinfo(hostname, None, family)
                seen: set[str] = set()
                entries: list[dict[str, Any]] = []
                for res in results:
                    addr: str = str(res[4][0])
                    if addr not in seen:
                        seen.add(addr)
                        entries.append({"type": record_type, "value": addr})
                return entries
            except socket.gaierror as e:
                raise CommandError(f"DNS lookup failed: {e}") from e

        try:
            import dns.resolver
        except ImportError:
            raise CommandError(
                "dnspython is required for advanced DNS lookups. Install with: pip install dnspython"
            ) from None

        try:
            answers = dns.resolver.resolve(hostname, record_type)
            entries = []
            for rdata in answers:
                entry: dict[str, Any] = {"type": record_type}
                if record_type == "MX":
                    entry["value"] = str(rdata.exchange).rstrip(".")
                    entry["priority"] = rdata.preference
                elif record_type == "SOA":
                    entry["value"] = str(rdata.mname).rstrip(".")
                    entry["rname"] = str(rdata.rname).rstrip(".")
                    entry["serial"] = rdata.serial
                elif record_type == "TXT":
                    entry["value"] = str(rdata)
                elif record_type in ("CNAME", "NS"):
                    entry["value"] = str(rdata.target).rstrip(".")
                else:
                    entry["value"] = str(rdata)
                entries.append(entry)
            return entries
        except dns.resolver.NoAnswer:
            return []
        except dns.resolver.NXDOMAIN:
            raise CommandError(f"Domain not found: {hostname}") from None
        except dns.exception.DNSException as e:
            raise CommandError(f"DNS lookup failed: {e}") from e

    @staticmethod
    def reverse_lookup(ip_address: str) -> str | None:
        try:
            hostname, _, _ = socket.gethostbyaddr(ip_address)
            return hostname
        except socket.herror:
            return None

    @staticmethod
    def supported_record_types() -> list[str]:
        return list(_DNS_RECORD_TYPES)
