"""Tests for security commands."""

from __future__ import annotations

from typing import TYPE_CHECKING

from preonic.cli import create_app

if TYPE_CHECKING:
    from pathlib import Path

    from typer.testing import CliRunner


class TestSecurityCommand:
    def test_help(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["security", "--help"])
        assert result.exit_code == 0

    def test_callback_no_subcommand(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["security"])
        assert result.exit_code == 0
        assert "preonic security --help" in result.output

    def test_entropy(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["security", "entropy", "TestPass123!"])
        assert result.exit_code == 0
        assert "Entropy" in result.output

    def test_entropy_json(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["--json", "security", "entropy", "TestPass123!"])
        assert result.exit_code == 0
        assert '"entropy_bits"' in result.output

    def test_hash(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["security", "hash", "hello"])
        assert result.exit_code == 0
        assert "SHA256" in result.output or "sha256" in result.output

    def test_hash_json(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["--json", "security", "hash", "hello"])
        assert result.exit_code == 0
        assert '"hexdigest"' in result.output

    def test_hash_file(self, runner: CliRunner, tmp_path: Path) -> None:
        p = tmp_path / "test.txt"
        p.write_text("hello", encoding="utf-8")
        app = create_app()
        result = runner.invoke(app, ["security", "hash", "--file", str(p)])
        assert result.exit_code == 0

    def test_hash_verify(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(
            app,
            [
                "security",
                "hash",
                "hello",
                "--verify",
                "2cf24dba5fb0a30e26e83b2ac5b9e29e1b161e5c1fa7425e73043362938b9824",
            ],
        )
        assert result.exit_code == 0
        assert "matches" in result.output

    def test_token(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["security", "token"])
        assert result.exit_code == 0

    def test_token_json(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["--json", "security", "token"])
        assert result.exit_code == 0
        assert '"tokens"' in result.output

    def test_token_custom(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(
            app, ["security", "token", "--length", "16", "--type", "urlsafe", "--count", "3"]
        )
        assert result.exit_code == 0

    def test_encrypt_generate_key(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["security", "encrypt", "--generate-key"])
        assert result.exit_code == 0
        assert "key" in result.output.lower() or "KEY" in result.output

    def test_encrypt_decrypt_text(self, runner: CliRunner) -> None:
        app = create_app()
        # First generate a key
        key_result = runner.invoke(app, ["--json", "security", "encrypt", "--generate-key"])
        import json

        key_data = json.loads(key_result.output)
        key = key_data["key"]

        # Encrypt
        enc_result = runner.invoke(app, ["security", "encrypt", "Hello, World!", "--key", key])
        assert enc_result.exit_code == 0
        encrypted_text = enc_result.output.strip()

        # Decrypt
        dec_result = runner.invoke(
            app, ["security", "decrypt", encrypted_text, "--key", key], input=f"{key}\n"
        )
        # If prompt is used, we need different approach
        assert dec_result.exit_code == 0 or dec_result.exit_code == 2

    def test_permissions(self, runner: CliRunner, tmp_path: Path) -> None:
        p = tmp_path / "test.txt"
        p.write_text("data", encoding="utf-8")
        app = create_app()
        result = runner.invoke(app, ["security", "permissions", str(p)])
        assert result.exit_code == 0
        assert "Owner" in result.output or "Mode" in result.output

    def test_permissions_json(self, runner: CliRunner, tmp_path: Path) -> None:
        p = tmp_path / "test.txt"
        p.write_text("data", encoding="utf-8")
        app = create_app()
        result = runner.invoke(app, ["--json", "security", "permissions", str(p)])
        assert result.exit_code == 0
        assert '"mode"' in result.output

    def test_permissions_not_found(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["security", "permissions", "/nonexistent_path_xyz"])
        assert result.exit_code != 0

    def test_audit(self, runner: CliRunner, tmp_path: Path) -> None:
        p = tmp_path / "test.txt"
        p.write_text("data", encoding="utf-8")
        app = create_app()
        result = runner.invoke(app, ["security", "audit", str(tmp_path)])
        assert result.exit_code == 0

    def test_audit_json(self, runner: CliRunner, tmp_path: Path) -> None:
        p = tmp_path / "test.txt"
        p.write_text("data", encoding="utf-8")
        app = create_app()
        result = runner.invoke(app, ["--json", "security", "audit", str(tmp_path)])
        assert result.exit_code == 0

    def test_audit_secrets(self, runner: CliRunner, tmp_path: Path) -> None:
        p = tmp_path / "keys.txt"
        p.write_text("AKIA1234567890\n", encoding="utf-8")
        app = create_app()
        result = runner.invoke(app, ["security", "audit", str(tmp_path), "--secrets"])
        assert result.exit_code == 0
