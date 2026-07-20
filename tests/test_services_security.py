"""Tests for SecurityService."""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from preonic.exceptions import CommandError
from preonic.services.security_service import SecurityService

if TYPE_CHECKING:
    from pathlib import Path


class TestSecurityServiceEntropy:
    def test_entropy_strong(self) -> None:
        result = SecurityService.calculate_entropy("Tr0ub4dor&3")
        assert result["entropy_bits"] > 30
        assert result["strength"] in ("Moderate", "Strong", "Very Strong")
        assert result["rating"] >= 3

    def test_entropy_weak(self) -> None:
        result = SecurityService.calculate_entropy("abc")
        assert result["strength"] == "Very Weak"
        assert result["rating"] == 1

    def test_entropy_empty(self) -> None:
        with pytest.raises(CommandError, match="Password cannot be empty"):
            SecurityService.calculate_entropy("")

    def test_entropy_common(self) -> None:
        result = SecurityService.calculate_entropy("password")
        assert result["is_common"] is True
        assert result["rating"] == 1

    def test_entropy_recommendations(self) -> None:
        result = SecurityService.calculate_entropy("weak")
        assert len(result["recommendations"]) > 0


class TestSecurityServiceHash:
    def test_hash_sha256(self) -> None:
        result = SecurityService.hash_data("hello", "sha256")
        assert result["algorithm"] == "sha256"
        assert len(result["hexdigest"]) == 64
        assert result["source"] == "text"

    def test_hash_sha512(self) -> None:
        result = SecurityService.hash_data("hello", "sha512")
        assert len(result["hexdigest"]) == 128

    def test_hash_blake2b(self) -> None:
        result = SecurityService.hash_data("hello", "blake2b")
        assert len(result["hexdigest"]) == 128

    def test_hash_file(self, tmp_path: Path) -> None:
        p = tmp_path / "test.txt"
        p.write_text("hello", encoding="utf-8")
        result = SecurityService.hash_data("", "sha256", file=p)
        assert result["source"] == str(p)
        assert len(result["hexdigest"]) == 64

    def test_hash_file_not_found(self) -> None:
        with pytest.raises(CommandError, match="File not found"):
            SecurityService.hash_data("", "sha256", file="/nonexistent/file.txt")

    def test_hash_unsupported_algorithm(self) -> None:
        with pytest.raises(CommandError, match="Unsupported algorithm"):
            SecurityService.hash_data("hello", "nonexistent_hash_algo_xyz")

    def test_hash_md5_warning(self, recwarn: pytest.WarningsRecorder) -> None:
        SecurityService.hash_data("hello", "md5")
        assert len(recwarn) >= 1
        assert "MD5" in str(recwarn[0].message)

    def test_verify_hash_match(self) -> None:
        result = SecurityService.verify_hash("hello", "2cf24dba5fb0a30e26e83b2ac5b9e29e1b161e5c1fa7425e73043362938b9824", "sha256")  # fmt: skip
        assert result["match"] is True

    def test_verify_hash_no_match(self) -> None:
        result = SecurityService.verify_hash("hello", "0000000000000000000000000000000000000000000000000000000000000000", "sha256")  # fmt: skip
        assert result["match"] is False


class TestSecurityServiceToken:
    def test_token_hex(self) -> None:
        token = SecurityService.generate_token(16, "hex")
        assert len(token) == 32  # hex: 16 bytes = 32 hex chars
        assert all(c in "0123456789abcdef" for c in token)

    def test_token_urlsafe(self) -> None:
        token = SecurityService.generate_token(16, "urlsafe")
        assert len(token) >= 16

    def test_token_random(self) -> None:
        token = SecurityService.generate_token(10, "random")
        assert len(token) == 10

    def test_token_unknown_type(self) -> None:
        with pytest.raises(CommandError, match="Unknown token type"):
            SecurityService.generate_token(10, "unknown")

    def test_token_invalid_length(self) -> None:
        with pytest.raises(CommandError, match="Token length must be at least 1"):
            SecurityService.generate_token(0, "hex")
