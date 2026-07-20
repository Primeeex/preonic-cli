"""Tests for common validators."""

from __future__ import annotations

from typing import TYPE_CHECKING

from preonic.core.validators import (
    validate_archive_format,
    validate_directory,
    validate_file,
    validate_file_exists,
    validate_hostname,
    validate_image_format,
    validate_ip_address,
    validate_json,
    validate_port,
    validate_url,
    validate_yaml,
)

if TYPE_CHECKING:
    from pathlib import Path


class TestValidateFile:
    def test_existing_file(self, tmp_path: Path) -> None:
        f = tmp_path / "test.txt"
        f.write_text("hi")
        r = validate_file(f)
        assert r.valid is True

    def test_missing_file(self, tmp_path: Path) -> None:
        r = validate_file(tmp_path / "nope.txt")
        assert r.valid is False

    def test_directory_fails(self, tmp_path: Path) -> None:
        r = validate_file(tmp_path, must_exist=False)
        assert r.valid is False
        assert "directory" in r.errors[0].lower()


class TestValidateFileExists:
    def test_exists(self, tmp_path: Path) -> None:
        f = tmp_path / "a.txt"
        f.write_text("x")
        r = validate_file_exists(f)
        assert r.valid is True

    def test_not_exists(self, tmp_path: Path) -> None:
        r = validate_file_exists(tmp_path / "missing.txt")
        assert r.valid is False


class TestValidateDirectory:
    def test_existing_dir(self, tmp_path: Path) -> None:
        r = validate_directory(tmp_path)
        assert r.valid is True

    def test_missing_dir(self, tmp_path: Path) -> None:
        r = validate_directory(tmp_path / "nope")
        assert r.valid is False

    def test_file_not_dir(self, tmp_path: Path) -> None:
        f = tmp_path / "file.txt"
        f.write_text("x")
        r = validate_directory(f, must_exist=False)
        assert r.valid is False


class TestValidateUrl:
    def test_valid(self) -> None:
        assert validate_url("https://example.com").valid
        assert validate_url("http://localhost:8080/path").valid

    def test_invalid(self) -> None:
        assert not validate_url("not-a-url").valid
        assert not validate_url("ftp://example.com").valid


class TestValidatePort:
    def test_valid(self) -> None:
        assert validate_port(80).valid
        assert validate_port("443").valid

    def test_out_of_range(self) -> None:
        assert not validate_port(0).valid
        assert not validate_port(70000).valid

    def test_not_integer(self) -> None:
        assert not validate_port("abc").valid


class TestValidateIPAddress:
    def test_valid_ipv4(self) -> None:
        r = validate_ip_address("192.168.1.1")
        assert r.valid is True

    def test_valid_ipv6(self) -> None:
        r = validate_ip_address("::1")
        assert r.valid is True

    def test_invalid(self) -> None:
        r = validate_ip_address("999.999.999.999")
        assert r.valid is False


class TestValidateHostname:
    def test_valid(self) -> None:
        assert validate_hostname("example.com").valid
        assert validate_hostname("my-host.local").valid

    def test_invalid(self) -> None:
        assert not validate_hostname("").valid
        assert not validate_hostname("-invalid").valid
        assert not validate_hostname("a" * 254).valid


class TestValidateJson:
    def test_valid(self) -> None:
        assert validate_json('{"a": 1}').valid

    def test_invalid(self) -> None:
        assert not validate_json("{bad json}").valid


class TestValidateYaml:
    def test_valid(self) -> None:
        assert validate_yaml("key: value").valid

    def test_invalid(self) -> None:
        assert not validate_yaml(":\n  bad: [yaml: {broken").valid


class TestValidateImageFormat:
    def test_valid(self) -> None:
        assert validate_image_format("photo.jpg").valid
        assert validate_image_format("icon.PNG").valid

    def test_invalid(self) -> None:
        assert not validate_image_format("readme.txt").valid


class TestValidateArchiveFormat:
    def test_valid(self) -> None:
        assert validate_archive_format("backup.tar.gz").valid
        assert validate_archive_format("archive.zip").valid

    def test_invalid(self) -> None:
        assert not validate_archive_format("image.png").valid
