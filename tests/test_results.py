"""Tests for shared models."""

from __future__ import annotations

from preonic.models.results import (
    ExitCode,
    FileInfo,
    OperationResult,
    Report,
    ReportItem,
    ReportItemStatus,
)
from preonic.models.validation import ValidationResult


class TestValidationResult:
    def test_ok(self) -> None:
        r = ValidationResult.ok("all good")
        assert r.valid is True
        assert r.message == "all good"
        assert r.errors == []

    def test_fail(self) -> None:
        r = ValidationResult.fail("err1", "err2")
        assert r.valid is False
        assert r.errors == ["err1", "err2"]

    def test_fail_with_message(self) -> None:
        r = ValidationResult.fail_with_message("summary", "e1")
        assert r.valid is False
        assert r.message == "summary"
        assert r.errors == ["e1"]


class TestOperationResult:
    def test_ok(self) -> None:
        r = OperationResult.ok(message="done", count=5)
        assert r.success is True
        assert r.data["count"] == 5

    def test_fail(self) -> None:
        r = OperationResult.fail("oops", exit_code=ExitCode.PERMISSION_DENIED)
        assert r.success is False
        assert r.exit_code == ExitCode.PERMISSION_DENIED


class TestReport:
    def test_empty_report(self) -> None:
        r = Report(title="Test")
        assert r.has_errors is False
        assert r.error_count == 0

    def test_report_with_errors(self) -> None:
        items = [
            ReportItem(name="a", status=ReportItemStatus.OK),
            ReportItem(name="b", status=ReportItemStatus.ERROR, detail="failed"),
            ReportItem(name="c", status=ReportItemStatus.WARNING),
        ]
        r = Report(title="Report", items=items)
        assert r.has_errors is True
        assert r.error_count == 1
        assert r.warning_count == 1


class TestExitCode:
    def test_values(self) -> None:
        assert ExitCode.OK == 0
        assert ExitCode.GENERAL_ERROR == 1
        assert ExitCode.USER_CANCELLED == 130


class TestFileInfo:
    def test_defaults(self) -> None:
        fi = FileInfo(path="/tmp/test")
        assert fi.size == 0
        assert fi.is_dir is False
        assert fi.is_symlink is False
