"""Tests for EncryptionService."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

from preonic.exceptions import CommandError
from preonic.services.encryption_service import EncryptionService


class TestEncryptionService:
    def test_generate_key(self) -> None:
        result = EncryptionService.generate_key()
        assert "key" in result
        assert len(result["key"]) > 0
        assert result["algorithm"] == "Fernet (AES-128-CBC + HMAC-SHA256)"

    def test_encrypt_decrypt_text(self) -> None:
        key_result = EncryptionService.generate_key()
        key = key_result["key"]

        encrypted = EncryptionService.encrypt_text("Hello, World!", key)
        assert encrypted["algorithm"] == "Fernet"
        assert encrypted["encrypted"] != "Hello, World!"

        decrypted = EncryptionService.decrypt_text(encrypted["encrypted"], key)
        assert decrypted["decrypted"] == "Hello, World!"

    def test_decrypt_wrong_key(self) -> None:
        key1 = EncryptionService.generate_key()["key"]
        key2 = EncryptionService.generate_key()["key"]

        encrypted = EncryptionService.encrypt_text("secret", key1)
        with pytest.raises(CommandError, match="Decryption failed"):
            EncryptionService.decrypt_text(encrypted["encrypted"], key2)

    def test_encrypt_file(self, tmp_path: Path) -> None:
        p = tmp_path / "secret.txt"
        p.write_text("Secret data", encoding="utf-8")
        key = EncryptionService.generate_key()["key"]

        result = EncryptionService.encrypt_file(p, key)
        assert result["original"] == str(p)
        assert result["encrypted"].endswith(".encrypted")
        assert p.with_suffix(".txt.encrypted").exists()

    def test_decrypt_file(self, tmp_path: Path) -> None:
        p = tmp_path / "secret.txt"
        p.write_text("Secret data", encoding="utf-8")
        key = EncryptionService.generate_key()["key"]

        enc_result = EncryptionService.encrypt_file(p, key)
        dec_result = EncryptionService.decrypt_file(Path(enc_result["encrypted"]), key)
        assert dec_result["decrypted"] == str(p)

    def test_encrypt_file_not_found(self) -> None:
        key = EncryptionService.generate_key()["key"]
        with pytest.raises(CommandError, match="File not found"):
            EncryptionService.encrypt_file(Path("/nonexistent.txt"), key)

    def test_no_cryptography(self, monkeypatch: pytest.MonkeyPatch) -> None:
        import builtins

        saved = {}
        for mod in list(sys.modules):
            if mod.startswith("cryptography"):
                saved[mod] = sys.modules.pop(mod)

        orig_import = builtins.__import__

        def mock_import(
            name: str,
            globals_: dict[str, object] | None = None,
            locals_: dict[str, object] | None = None,
            fromlist: tuple[str, ...] = (),
            level: int = 0,
        ) -> object:
            if name == "cryptography" or name.startswith("cryptography."):
                raise ImportError("No cryptography")
            return orig_import(name, globals_, locals_, fromlist, level)

        monkeypatch.setattr(builtins, "__import__", mock_import)
        with pytest.raises(CommandError, match="cryptography is required"):
            EncryptionService.generate_key()

        for mod, val in saved.items():
            sys.modules[mod] = val
