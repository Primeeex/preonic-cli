"""Authenticated encryption/decryption service using Fernet."""

from __future__ import annotations

from pathlib import Path  # noqa: TC003
from typing import Any

from preonic.exceptions import CommandError

__all__ = [
    "EncryptionService",
]


class EncryptionService:
    """Encrypt and decrypt text/files using Fernet (AES-128-CBC + HMAC-SHA256)."""

    @staticmethod
    def _get_fernet(key: bytes) -> Any:
        try:
            from cryptography.fernet import Fernet
        except ImportError:
            raise CommandError(
                "cryptography is required for encryption. Install with: pip install cryptography"
            ) from None
        return Fernet(key)

    @staticmethod
    def generate_key() -> dict[str, Any]:
        try:
            from cryptography.fernet import Fernet
        except ImportError:
            raise CommandError(
                "cryptography is required. Install with: pip install cryptography"
            ) from None
        key = Fernet.generate_key()
        return {"key": key.decode("utf-8"), "algorithm": "Fernet (AES-128-CBC + HMAC-SHA256)"}

    @staticmethod
    def encrypt_text(text: str, key: str | bytes) -> dict[str, Any]:
        if isinstance(key, str):
            key = key.encode("utf-8")
        f = EncryptionService._get_fernet(key)
        encrypted = f.encrypt(text.encode("utf-8"))
        return {
            "encrypted": encrypted.decode("utf-8"),
            "algorithm": "Fernet",
        }

    @staticmethod
    def decrypt_text(encrypted_text: str, key: str | bytes) -> dict[str, Any]:
        if isinstance(key, str):
            key = key.encode("utf-8")
        f = EncryptionService._get_fernet(key)
        try:
            decrypted = f.decrypt(encrypted_text.encode("utf-8"))
            return {
                "decrypted": decrypted.decode("utf-8"),
                "algorithm": "Fernet",
            }
        except Exception as e:
            raise CommandError(f"Decryption failed: {e}") from e

    @staticmethod
    def encrypt_file(file_path: Path, key: str | bytes) -> dict[str, Any]:
        if not file_path.exists():
            raise CommandError(f"File not found: {file_path}")
        if isinstance(key, str):
            key = key.encode("utf-8")
        f = EncryptionService._get_fernet(key)

        encrypted_path = file_path.with_suffix(file_path.suffix + ".encrypted")
        try:
            data = file_path.read_bytes()
            encrypted = f.encrypt(data)
            encrypted_path.write_bytes(encrypted)
            return {
                "original": str(file_path),
                "encrypted": str(encrypted_path),
                "algorithm": "Fernet",
            }
        except Exception as e:
            raise CommandError(f"Encryption failed: {e}") from e

    @staticmethod
    def decrypt_file(file_path: Path, key: str | bytes) -> dict[str, Any]:
        if not file_path.exists():
            raise CommandError(f"File not found: {file_path}")
        if isinstance(key, str):
            key = key.encode("utf-8")
        f = EncryptionService._get_fernet(key)

        decrypted_path = file_path.with_suffix("")
        if file_path.suffix == ".encrypted":
            decrypted_path = file_path.with_suffix("")

        try:
            data = file_path.read_bytes()
            decrypted = f.decrypt(data)
            decrypted_path.write_bytes(decrypted)
            return {
                "encrypted": str(file_path),
                "decrypted": str(decrypted_path),
                "algorithm": "Fernet",
            }
        except Exception as e:
            raise CommandError(f"Decryption failed: {e}") from e
