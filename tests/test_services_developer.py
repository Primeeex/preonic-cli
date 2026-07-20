from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from preonic.exceptions import CommandError
from preonic.services.developer import DeveloperService

if TYPE_CHECKING:
    from pathlib import Path


class TestDeveloperServiceUUID:
    def test_uuid4_default(self) -> None:
        uuids = DeveloperService.generate_uuid(version=4)
        assert len(uuids) == 1
        assert len(uuids[0]) == 36

    def test_uuid1(self) -> None:
        uuids = DeveloperService.generate_uuid(version=1)
        assert len(uuids) == 1
        assert len(uuids[0]) == 36

    def test_multiple(self) -> None:
        uuids = DeveloperService.generate_uuid(count=3)
        assert len(set(uuids)) == 3

    def test_unsupported_version(self) -> None:
        with pytest.raises(CommandError):
            DeveloperService.generate_uuid(version=3)

    def test_uuid_format(self) -> None:
        uuids = DeveloperService.generate_uuid(version=4)
        parts = uuids[0].split("-")
        assert len(parts) == 5


class TestDeveloperServiceHash:
    def test_hash_string(self) -> None:
        result = DeveloperService.hash_data("hello")
        assert isinstance(result, str)
        assert len(result) == 64

    def test_hash_algorithm(self) -> None:
        result = DeveloperService.hash_data("hello", algorithm="md5")
        assert len(result) == 32

    def test_hash_file(self, tmp_path: Path) -> None:
        f = tmp_path / "test.txt"
        f.write_text("hello")
        result = DeveloperService.hash_data("", file=f)
        assert len(result) == 64

    def test_hash_file_not_found(self) -> None:
        with pytest.raises(CommandError):
            DeveloperService.hash_data("", file="nonexistent.txt")

    def test_unsupported_algorithm(self) -> None:
        with pytest.raises(CommandError):
            DeveloperService.hash_data("hello", algorithm="bad_algo")


class TestDeveloperServiceBase64:
    def test_encode(self) -> None:
        result = DeveloperService.base64_encode("hello")
        assert result == "aGVsbG8="

    def test_decode(self) -> None:
        result = DeveloperService.base64_decode("aGVsbG8=")
        assert result == "hello"

    def test_encode_file(self, tmp_path: Path) -> None:
        f = tmp_path / "test.bin"
        f.write_bytes(b"hello")
        result = DeveloperService.base64_encode("", file=f)
        assert result == "aGVsbG8="

    def test_decode_invalid(self) -> None:
        with pytest.raises(CommandError):
            DeveloperService.base64_decode("abc")


class TestDeveloperServiceAvailableAlgorithms:
    def test_returns_list(self) -> None:
        algos = DeveloperService.available_algorithms()
        assert isinstance(algos, list)
        assert "sha256" in algos
        assert "md5" in algos


class TestDeveloperServiceTimestampConvert:
    def test_unix_timestamp(self) -> None:
        result = DeveloperService.timestamp_convert("0")
        assert result["unix"] == 0
        assert "1970" in result["date"]

    def test_millisecond_timestamp(self) -> None:
        result = DeveloperService.timestamp_convert("1500000000000")
        assert result["unix"] == 1500000000

    def test_iso_8601(self) -> None:
        result = DeveloperService.timestamp_convert("2024-01-15T12:00:00")
        assert result["unix"] > 0
        assert "2024-01-15" in result["date"]

    def test_invalid(self) -> None:
        with pytest.raises(CommandError):
            DeveloperService.timestamp_convert("not-a-timestamp")


class TestDeveloperServiceRegex:
    def test_valid_pattern_match(self) -> None:
        result = DeveloperService.regex_test(r"\d+", "abc123def")
        assert result["valid"] is True
        assert result["match_count"] == 1
        assert result["matches"] == ["123"]

    def test_no_match(self) -> None:
        result = DeveloperService.regex_test(r"\d+", "abcdef")
        assert result["valid"] is True
        assert result["match_count"] == 0

    def test_invalid_pattern(self) -> None:
        result = DeveloperService.regex_test(r"[invalid", "test")
        assert result["valid"] is False
        assert "error" in result

    def test_full_match(self) -> None:
        result = DeveloperService.regex_test(r"abc", "abc")
        assert result["full_match"] is True

    def test_multiple_matches(self) -> None:
        result = DeveloperService.regex_test(r"\d+", "123 456 789")
        assert result["match_count"] == 3


class TestDeveloperServiceGitignore:
    def test_python_template(self) -> None:
        result = DeveloperService.gitignore_template("python")
        assert result is not None
        assert "__pycache__" in result

    def test_node_template(self) -> None:
        result = DeveloperService.gitignore_template("node")
        assert result is not None
        assert "node_modules" in result

    def test_unknown_template(self) -> None:
        result = DeveloperService.gitignore_template("unknown")
        assert result is None

    def test_case_insensitive(self) -> None:
        result = DeveloperService.gitignore_template("Python")
        assert result is not None
        assert "__pycache__" in result

    def test_available_templates(self) -> None:
        templates = DeveloperService.available_gitignore_templates()
        assert "python" in templates
        assert "node" in templates
        assert "go" in templates
