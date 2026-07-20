"""Hashing service — text and file hashing with HMAC support."""

from __future__ import annotations

import hashlib
import hmac
from pathlib import Path
from typing import Any

from preonic.exceptions import CommandError

__all__ = [
    "HashService",
]

_SUPPORTED_ALGORITHMS = [
    "md5",
    "sha1",
    "sha224",
    "sha256",
    "sha384",
    "sha512",
    "blake2b",
    "blake2s",
]


class HashService:
    """Hash text and files, verify hashes and HMACs."""

    @staticmethod
    def _get_hash(algorithm: str, secret: str | bytes | None = None) -> Any:
        algorithm = algorithm.lower()
        if algorithm not in _SUPPORTED_ALGORITHMS:
            raise CommandError(
                f"Unsupported algorithm: {algorithm}. Supported: {', '.join(_SUPPORTED_ALGORITHMS)}"
            )
        if secret is not None:
            if isinstance(secret, str):
                secret = secret.encode("utf-8")
            return hmac.new(secret, digestmod=algorithm)
        return hashlib.new(algorithm)

    @staticmethod
    def hash_text(
        text: str,
        algorithm: str = "sha256",
        secret: str | bytes | None = None,
    ) -> dict[str, Any]:
        """Hash a text string."""
        h = HashService._get_hash(algorithm, secret)
        h.update(text.encode("utf-8"))
        result = h.hexdigest()
        return {
            "hash": result,
            "algorithm": algorithm,
            "length": len(result),
            "input_length": len(text),
            "hmac": secret is not None,
        }

    @staticmethod
    def hash_file(
        path: Path,
        algorithm: str = "sha256",
        chunk_size: int = 8192,
    ) -> dict[str, Any]:
        """Hash a file's contents."""
        p = Path(path)
        if not p.exists():
            raise CommandError(f"File not found: {path}")
        if not p.is_file():
            raise CommandError(f"Not a file: {path}")

        h = hashlib.new(algorithm.lower())
        bytes_read = 0
        try:
            with open(p, "rb") as f:
                while True:
                    chunk = f.read(chunk_size)
                    if not chunk:
                        break
                    h.update(chunk)
                    bytes_read += len(chunk)
        except OSError as e:
            raise CommandError(f"Failed to read file: {e}") from e

        return {
            "hash": h.hexdigest(),
            "algorithm": algorithm,
            "file": str(p),
            "size_bytes": bytes_read,
            "length": len(h.hexdigest()),
        }

    @staticmethod
    def verify(
        data: str,
        hash_value: str,
        algorithm: str = "sha256",
        secret: str | bytes | None = None,
    ) -> dict[str, Any]:
        """Verify data against an expected hash or HMAC."""
        h = HashService._get_hash(algorithm, secret)
        h.update(data.encode("utf-8"))
        computed = h.hexdigest()
        match = hmac.compare_digest(computed, hash_value)
        return {
            "match": match,
            "algorithm": algorithm,
            "computed": computed,
            "expected": hash_value,
            "hmac": secret is not None,
        }
