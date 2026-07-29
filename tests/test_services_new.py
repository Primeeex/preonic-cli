"""Tests for the new v1.2.0 services."""

from __future__ import annotations

import datetime
from typing import TYPE_CHECKING
from unittest.mock import MagicMock, patch

import pytest

from preonic.exceptions import CommandError, FilesystemError

if TYPE_CHECKING:
    from pathlib import Path


# ── MathService ───────────────────────────────────────────────────────


class TestMathServiceEvaluate:
    def test_basic(self) -> None:
        from preonic.services.math_service import MathService

        assert MathService.evaluate("2 + 3") == 5.0

    def test_function(self) -> None:
        from preonic.services.math_service import MathService

        assert MathService.evaluate("sqrt(16)") == 4.0

    def test_nested(self) -> None:
        from preonic.services.math_service import MathService

        assert MathService.evaluate("(2 + 3) * 4") == 20.0

    def test_empty_raises(self) -> None:
        from preonic.services.math_service import MathService

        with pytest.raises(CommandError):
            MathService.evaluate("")

    def test_disallowed_chars(self) -> None:
        from preonic.services.math_service import MathService

        with pytest.raises(CommandError):
            MathService.evaluate("DROP TABLE")


class TestMathServicePrimes:
    def test_is_prime(self) -> None:
        from preonic.services.math_service import MathService

        assert MathService.is_prime(7) is True
        assert MathService.is_prime(4) is False
        assert MathService.is_prime(1) is False
        assert MathService.is_prime(2) is True

    def test_primes_up_to(self) -> None:
        from preonic.services.math_service import MathService

        assert MathService.primes_up_to(10) == [2, 3, 5, 7]

    def test_primes_up_to_small(self) -> None:
        from preonic.services.math_service import MathService

        assert MathService.primes_up_to(1) == []


class TestMathServiceFactorial:
    def test_factorial(self) -> None:
        from preonic.services.math_service import MathService

        assert MathService.factorial(5) == 120
        assert MathService.factorial(0) == 1

    def test_negative_raises(self) -> None:
        from preonic.services.math_service import MathService

        with pytest.raises(CommandError):
            MathService.factorial(-1)


class TestMathServiceGcdLcm:
    def test_gcd(self) -> None:
        from preonic.services.math_service import MathService

        assert MathService.gcd(12, 8) == 4
        assert MathService.gcd(7, 7) == 7

    def test_lcm(self) -> None:
        from preonic.services.math_service import MathService

        assert MathService.lcm(4, 6) == 12
        assert MathService.lcm(0, 5) == 0


class TestMathServiceFibonacci:
    def test_fibonacci(self) -> None:
        from preonic.services.math_service import MathService

        assert MathService.fibonacci(5) == [0, 1, 1, 2, 3]

    def test_fibonacci_one(self) -> None:
        from preonic.services.math_service import MathService

        assert MathService.fibonacci(1) == [0]

    def test_fibonacci_zero(self) -> None:
        from preonic.services.math_service import MathService

        assert MathService.fibonacci(0) == []


class TestMathServicePercentage:
    def test_percentage(self) -> None:
        from preonic.services.math_service import MathService

        assert MathService.percentage(25, 200) == 12.5

    def test_zero_total_raises(self) -> None:
        from preonic.services.math_service import MathService

        with pytest.raises(CommandError):
            MathService.percentage(1, 0)


class TestMathServiceConvertBase:
    def test_binary_to_hex(self) -> None:
        from preonic.services.math_service import MathService

        assert MathService.convert_base("1010", 2, 10) == "10"

    def test_decimal_to_hex(self) -> None:
        from preonic.services.math_service import MathService

        assert MathService.convert_base("255", 10, 16) == "ff"

    def test_invalid_base(self) -> None:
        from preonic.services.math_service import MathService

        with pytest.raises(CommandError):
            MathService.convert_base("1", 1, 10)


# ── PathService ───────────────────────────────────────────────────────


class TestPathService:
    def test_normalize(self) -> None:
        from preonic.services.path_service import PathService

        result = PathService.normalize("/foo//bar/../baz")
        assert "baz" in result

    def test_resolve(self, tmp_path: Path) -> None:
        from preonic.services.path_service import PathService

        result = PathService.resolve(str(tmp_path))
        assert tmp_path.name in result

    def test_exists(self, tmp_path: Path) -> None:
        from preonic.services.path_service import PathService

        assert PathService.exists(str(tmp_path)) is True
        assert PathService.exists(str(tmp_path / "nonexistent")) is False

    def test_join(self) -> None:
        from preonic.services.path_service import PathService

        result = PathService.join("foo", "bar", "baz.txt")
        assert "foo" in result
        assert "bar" in result
        assert "baz.txt" in result

    def test_join_empty_raises(self) -> None:
        from preonic.services.path_service import PathService

        with pytest.raises(CommandError):
            PathService.join()

    def test_split(self) -> None:
        from preonic.services.path_service import PathService

        result = PathService.split("/foo/bar.txt")
        assert result["name"] == "bar.txt"
        assert result["stem"] == "bar"
        assert result["suffix"] == ".txt"

    def test_info(self, tmp_path: Path) -> None:
        from preonic.services.path_service import PathService

        p = tmp_path / "info.txt"
        p.write_text("test", encoding="utf-8")
        result = PathService.info(str(p))
        assert result["type"] == "file"
        assert result["exists"] is True

    def test_info_nonexistent(self) -> None:
        from preonic.services.path_service import PathService

        with pytest.raises(CommandError):
            PathService.info("/nonexistent/path")


# ── FileService ───────────────────────────────────────────────────────


class TestFileService:
    def test_touch(self, tmp_path: Path) -> None:
        from preonic.services.file_service import FileService

        p = str(tmp_path / "new.txt")
        result = FileService.touch(p)
        assert result["action"] == "created"
        assert (tmp_path / "new.txt").exists()

    def test_size(self, tmp_path: Path) -> None:
        from preonic.services.file_service import FileService

        p = tmp_path / "sized.txt"
        p.write_text("hello", encoding="utf-8")
        result = FileService.size(str(p))
        assert result["size_bytes"] == 5

    def test_size_nonexistent(self, tmp_path: Path) -> None:
        from preonic.services.file_service import FileService

        with pytest.raises(FilesystemError):
            FileService.size(str(tmp_path / "nope.txt"))

    def test_checksum(self, tmp_path: Path) -> None:
        from preonic.services.file_service import FileService

        p = tmp_path / "hash.txt"
        p.write_text("test", encoding="utf-8")
        result = FileService.checksum(str(p))
        assert result["algorithm"] == "sha256"
        assert len(result["hash"]) == 64

    def test_head(self, tmp_path: Path) -> None:
        from preonic.services.file_service import FileService

        p = tmp_path / "lines.txt"
        p.write_text("a\nb\nc\n", encoding="utf-8")
        result = FileService.head(str(p), lines=2)
        assert result["lines_returned"] == 2
        assert "a" in result["content"]
        assert "b" in result["content"]

    def test_tail(self, tmp_path: Path) -> None:
        from preonic.services.file_service import FileService

        p = tmp_path / "lines.txt"
        p.write_text("a\nb\nc\n", encoding="utf-8")
        result = FileService.tail(str(p), lines=2)
        assert result["lines_returned"] == 2
        assert "b" in result["content"]
        assert "c" in result["content"]

    def test_copy(self, tmp_path: Path) -> None:
        from preonic.services.file_service import FileService

        src = tmp_path / "src.txt"
        src.write_text("data", encoding="utf-8")
        dst = tmp_path / "dst.txt"
        FileService.copy(str(src), str(dst))
        assert dst.exists()
        assert dst.read_text(encoding="utf-8") == "data"

    def test_copy_nonexistent_raises(self, tmp_path: Path) -> None:
        from preonic.services.file_service import FileService

        with pytest.raises(FilesystemError):
            FileService.copy(str(tmp_path / "nope.txt"), str(tmp_path / "dst.txt"))

    def test_move(self, tmp_path: Path) -> None:
        from preonic.services.file_service import FileService

        src = tmp_path / "src.txt"
        src.write_text("data", encoding="utf-8")
        dst = tmp_path / "dst.txt"
        FileService.move(str(src), str(dst))
        assert dst.exists()
        assert not src.exists()

    def test_delete(self, tmp_path: Path) -> None:
        from preonic.services.file_service import FileService

        p = tmp_path / "delete_me.txt"
        p.write_text("bye", encoding="utf-8")
        result = FileService.delete(str(p))
        assert result["deleted"] is True
        assert not p.exists()


# ── DateService ───────────────────────────────────────────────────────


class TestDateService:
    def test_today(self) -> None:
        from preonic.services.date_service import DateService

        data = DateService.today()
        assert data["date"] == datetime.date.today().isoformat()
        assert "day_of_week" in data

    def test_tomorrow(self) -> None:
        from preonic.services.date_service import DateService

        data = DateService.tomorrow()
        expected = (datetime.date.today() + datetime.timedelta(days=1)).isoformat()
        assert data["date"] == expected

    def test_yesterday(self) -> None:
        from preonic.services.date_service import DateService

        data = DateService.yesterday()
        expected = (datetime.date.today() - datetime.timedelta(days=1)).isoformat()
        assert data["date"] == expected

    def test_weekday(self) -> None:
        from preonic.services.date_service import DateService

        data = DateService.weekday("2024-01-01")
        assert data["day_of_week"] == "Monday"
        assert data["is_weekend"] is False

    def test_weekday_weekend(self) -> None:
        from preonic.services.date_service import DateService

        data = DateService.weekday("2024-01-06")
        assert data["is_weekend"] is True

    def test_diff(self) -> None:
        from preonic.services.date_service import DateService

        data = DateService.diff("2024-01-10", "2024-01-01")
        assert data["days"] == 9
        assert data["is_past"] is True

    def test_invalid_date(self) -> None:
        from preonic.services.date_service import DateService

        with pytest.raises(CommandError):
            DateService.weekday("not-a-date")


# ── ArchiveService ────────────────────────────────────────────────────


class TestArchiveService:
    def test_create_zip(self, tmp_path: Path) -> None:
        from preonic.services.archive_service import ArchiveService

        src = tmp_path / "file.txt"
        src.write_text("hello", encoding="utf-8")
        archive = tmp_path / "out.zip"
        result = ArchiveService.create_zip([str(src)], str(archive))
        assert result["file_count"] == 1
        assert archive.exists()

    def test_extract_zip(self, tmp_path: Path) -> None:
        from preonic.services.archive_service import ArchiveService

        src = tmp_path / "file.txt"
        src.write_text("hello", encoding="utf-8")
        archive = tmp_path / "out.zip"
        ArchiveService.create_zip([str(src)], str(archive))

        dest = tmp_path / "extracted"
        result = ArchiveService.extract_zip(str(archive), str(dest))
        assert result["file_count"] == 1
        assert (dest / "file.txt").exists()

    def test_list_archive(self, tmp_path: Path) -> None:
        from preonic.services.archive_service import ArchiveService

        src = tmp_path / "file.txt"
        src.write_text("hello", encoding="utf-8")
        archive = tmp_path / "out.zip"
        ArchiveService.create_zip([str(src)], str(archive))

        result = ArchiveService.list_archive(str(archive))
        assert result["format"] == "zip"
        assert result["file_count"] == 1
        assert result["entries"][0]["name"] == "file.txt"

    def test_list_nonexistent(self) -> None:
        from preonic.services.archive_service import ArchiveService

        with pytest.raises(CommandError):
            ArchiveService.list_archive("/nonexistent/archive.zip")


# ── HttpService ───────────────────────────────────────────────────────


class TestHttpService:
    def test_invalid_url(self) -> None:
        from preonic.services.http_service import HttpService

        with pytest.raises(CommandError):
            HttpService.request("GET", "not-a-url")

    def test_request_mocked(self) -> None:
        from preonic.services.http_service import HttpService

        mock_response = MagicMock()
        mock_response.headers = {"Content-Type": "text/plain", "Content-Length": "5"}
        mock_response.read.return_value = b"hello"
        mock_response.status = 200
        mock_response.reason = "OK"
        mock_response.url = "https://example.com"

        mock_opener = MagicMock()
        mock_opener.open.return_value = mock_response

        with patch(
            "preonic.services.http_service.urllib.request.build_opener", return_value=mock_opener
        ):
            result = HttpService.request("GET", "https://example.com", follow_redirects=False)

        assert result["status_code"] == 200
        assert result["body"] == "hello"

    def test_get_mocked(self) -> None:
        from preonic.services.http_service import HttpService

        mock_response = MagicMock()
        mock_response.headers = {"Content-Type": "application/json", "Content-Length": "2"}
        mock_response.read.return_value = b'{"ok": true}'
        mock_response.status = 200
        mock_response.reason = "OK"
        mock_response.url = "https://api.test"

        mock_opener = MagicMock()
        mock_opener.open.return_value = mock_response

        with patch(
            "preonic.services.http_service.urllib.request.build_opener", return_value=mock_opener
        ):
            result = HttpService.get("https://api.test")

        assert result["status_code"] == 200
        assert isinstance(result["body"], dict)
        assert result["body"]["ok"] is True

    def test_post_mocked(self) -> None:
        from preonic.services.http_service import HttpService

        mock_response = MagicMock()
        mock_response.headers = {"Content-Type": "text/plain", "Content-Length": "2"}
        mock_response.read.return_value = b"ok"
        mock_response.status = 200
        mock_response.reason = "OK"
        mock_response.url = "https://api.test"

        mock_opener = MagicMock()
        mock_opener.open.return_value = mock_response

        with patch(
            "preonic.services.http_service.urllib.request.build_opener", return_value=mock_opener
        ):
            result = HttpService.post("https://api.test", body="test")

        assert result["status_code"] == 200

    def test_http_error_mocked(self) -> None:
        import urllib.error

        from preonic.services.http_service import HttpService

        exc = urllib.error.HTTPError(
            url="https://test.com",
            code=404,
            msg="Not Found",
            hdrs=MagicMock(),
            fp=MagicMock(read=MagicMock(return_value=b"not found")),
        )
        exc.url = "https://test.com"

        mock_opener = MagicMock()
        mock_opener.open.side_effect = exc

        with patch(
            "preonic.services.http_service.urllib.request.build_opener", return_value=mock_opener
        ):
            result = HttpService.request("GET", "https://test.com", follow_redirects=False)

        assert result["status_code"] == 404
        assert "error" in result
