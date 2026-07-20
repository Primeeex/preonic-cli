"""UUID generation service."""

from __future__ import annotations

import uuid
from typing import Any

from preonic.exceptions import CommandError

__all__ = [
    "UUIDService",
]

_UUID_NAMESPACES = {
    "dns": uuid.NAMESPACE_DNS,
    "url": uuid.NAMESPACE_URL,
    "oid": uuid.NAMESPACE_OID,
    "x500": uuid.NAMESPACE_X500,
}


class UUIDService:
    """Generate UUIDs of various versions."""

    @staticmethod
    def v1() -> dict[str, Any]:
        """Generate a UUID v1 (timestamp-based)."""
        u = uuid.uuid1()
        return {
            "uuid": str(u),
            "version": 1,
            "hex": u.hex,
            "fields": {
                "time_low": u.time_low,
                "time_mid": u.time_mid,
                "time_hi_version": u.time_hi_version,
                "clock_seq_hi_variant": u.clock_seq_hi_variant,
                "clock_seq_low": u.clock_seq_low,
                "node": u.node,
            },
        }

    @staticmethod
    def v4() -> dict[str, Any]:
        """Generate a UUID v4 (random)."""
        u = uuid.uuid4()
        return {
            "uuid": str(u),
            "version": 4,
            "hex": u.hex,
        }

    @staticmethod
    def v5(name: str, namespace: str = "url") -> dict[str, Any]:
        """Generate a UUID v5 (SHA-1 name-based)."""
        ns = _UUID_NAMESPACES.get(namespace.lower())
        if ns is None:
            try:
                ns = uuid.UUID(namespace)
            except ValueError:
                raise CommandError(
                    f"Invalid namespace: {namespace}. Use one of: {', '.join(_UUID_NAMESPACES.keys())} or a UUID string."
                ) from None
        u = uuid.uuid5(ns, name)
        return {
            "uuid": str(u),
            "version": 5,
            "hex": u.hex,
            "name": name,
            "namespace": namespace,
        }

    @staticmethod
    def bulk(count: int = 10, version: int = 4) -> list[dict[str, Any]]:
        """Generate multiple UUIDs."""
        if count < 1 or count > 10000:
            raise CommandError("Count must be between 1 and 10000.")
        if version not in (1, 4):
            raise CommandError("Only versions 1 and 4 are supported for bulk generation.")

        results: list[dict[str, Any]] = []
        for _ in range(count):
            if version == 1:
                results.append({"uuid": str(uuid.uuid1()), "version": 1})
            else:
                results.append({"uuid": str(uuid.uuid4()), "version": 4})
        return results
