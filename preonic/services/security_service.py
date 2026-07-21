"""Security utilities — entropy, hashing, token generation."""

from __future__ import annotations

import hashlib
import math
import secrets
import string
from pathlib import Path
from typing import Any

from preonic.exceptions import CommandError

__all__ = [
    "SecurityService",
]


class SecurityService:
    """Calculate entropy, hash data, and generate secure tokens."""

    COMMON_PATTERNS: list[str] = [  # noqa: RUF012
        "password",
        "123456",
        "qwerty",
        "admin",
        "letmein",
        "welcome",
        "monkey",
        "dragon",
        "master",
        "abc123",
    ]

    @staticmethod
    def calculate_entropy(password: str) -> dict[str, Any]:
        if not password:
            raise CommandError("Password cannot be empty.")

        pool_size = 0
        if any(c.islower() for c in password):
            pool_size += 26
        if any(c.isupper() for c in password):
            pool_size += 26
        if any(c.isdigit() for c in password):
            pool_size += 10
        if any(c in string.punctuation for c in password):
            pool_size += 32

        if pool_size == 0:
            pool_size = 1

        entropy_bits = len(password) * math.log2(pool_size)
        crack_time_seconds = 2 ** (entropy_bits - 1) / 1e9

        if entropy_bits < 28:
            strength = "Very Weak"
            rating = 1
        elif entropy_bits < 36:
            strength = "Weak"
            rating = 2
        elif entropy_bits < 60:
            strength = "Moderate"
            rating = 3
        elif entropy_bits < 80:
            strength = "Strong"
            rating = 4
        else:
            strength = "Very Strong"
            rating = 5

        is_common = password.lower() in SecurityService.COMMON_PATTERNS

        recommendations: list[str] = []
        if len(password) < 8:
            recommendations.append("Use at least 8 characters.")
        if not any(c.islower() for c in password):
            recommendations.append("Add lowercase letters.")
        if not any(c.isupper() for c in password):
            recommendations.append("Add uppercase letters.")
        if not any(c.isdigit() for c in password):
            recommendations.append("Add digits.")
        if not any(c in string.punctuation for c in password):
            recommendations.append("Add special characters.")
        if is_common:
            recommendations.append("Avoid common passwords.")
            rating = 1
            strength = "Very Weak"

        return {
            "entropy_bits": round(entropy_bits, 2),
            "crack_time_seconds": int(crack_time_seconds),
            "strength": strength,
            "rating": rating,
            "is_common": is_common,
            "recommendations": recommendations,
        }

    @staticmethod
    def hash_data(
        data: str,
        algorithm: str = "sha256",
        *,
        file: str | Path | None = None,
    ) -> dict[str, Any]:
        supported = sorted(
            a
            for a in hashlib.algorithms_available
            if not a.startswith("shake") and a not in ("sm3", "blake2b", "blake2s")
        )
        if algorithm not in hashlib.algorithms_available:
            raise CommandError(
                f"Unsupported algorithm: {algorithm}. Supported: {', '.join(supported)}"
            )

        if algorithm == "md5":
            import warnings

            warnings.warn(
                "MD5 is not cryptographically secure. Use SHA256 or higher.", stacklevel=2
            )

        try:
            h = hashlib.new(algorithm)
        except ValueError:
            raise CommandError(f"Unsupported algorithm: {algorithm}") from None

        if file:
            path = Path(file)
            if not path.exists():
                raise CommandError(f"File not found: {path}")
            h.update(path.read_bytes())
            source = str(path)
        else:
            h.update(data.encode("utf-8"))
            source = "text"

        return {
            "algorithm": algorithm,
            "hexdigest": h.hexdigest(),
            "digest_size": h.digest_size,
            "source": source,
        }

    @staticmethod
    def verify_hash(
        data: str,
        expected_hash: str,
        algorithm: str = "sha256",
        *,
        file: str | Path | None = None,
    ) -> dict[str, Any]:
        import hmac

        result = SecurityService.hash_data(data, algorithm, file=file)
        match = hmac.compare_digest(result["hexdigest"], expected_hash.lower())
        return {
            "algorithm": algorithm,
            "expected": expected_hash,
            "computed": result["hexdigest"],
            "match": match,
        }

    @staticmethod
    def generate_token(
        length: int = 32,
        token_type: str = "hex",
    ) -> str:
        if length < 1:
            raise CommandError("Token length must be at least 1.")
        if token_type == "hex":
            return secrets.token_hex(length)
        elif token_type == "urlsafe":
            return secrets.token_urlsafe(length)
        elif token_type == "random":
            alphabet = string.ascii_letters + string.digits
            return "".join(secrets.choice(alphabet) for _ in range(length))
        else:
            raise CommandError(
                f"Unknown token type: {token_type}. Supported: hex, urlsafe, random."
            )
