"""Shared result and report models."""

from __future__ import annotations

from datetime import datetime  # noqa: TC003
from enum import Enum, StrEnum
from typing import Any

from pydantic import BaseModel, Field

__all__ = [
    "ExitCode",
    "FileInfo",
    "OperationResult",
    "Report",
    "ReportItem",
]


class ExitCode(int, Enum):
    """Standard exit codes for the application."""

    OK = 0
    GENERAL_ERROR = 1
    MISUSE = 2
    CANNOT_OPEN = 3
    DATA_ERROR = 4
    PERMISSION_DENIED = 5
    CONFIG_ERROR = 6
    USER_CANCELLED = 130


class OperationResult(BaseModel):
    """Result of a command operation."""

    success: bool
    message: str | None = None
    data: dict[str, Any] = Field(default_factory=dict)
    exit_code: ExitCode = ExitCode.OK

    @classmethod
    def ok(cls, message: str | None = None, **data: Any) -> OperationResult:
        return cls(success=True, message=message, data=data)

    @classmethod
    def fail(
        cls,
        message: str | None = None,
        exit_code: ExitCode = ExitCode.GENERAL_ERROR,
        **data: Any,
    ) -> OperationResult:
        return cls(success=False, message=message, data=data, exit_code=exit_code)


class FileInfo(BaseModel):
    """Metadata about a file or directory."""

    path: str
    size: int = 0
    modified: datetime | None = None
    created: datetime | None = None
    is_dir: bool = False
    is_symlink: bool = False
    permissions: str = ""
    mime_type: str | None = None
    extension: str = ""


class ReportItemStatus(StrEnum):
    """Status of a single report item."""

    OK = "ok"
    ERROR = "error"
    WARNING = "warning"
    INFO = "info"


class ReportItem(BaseModel):
    """A single item in a report."""

    name: str
    status: ReportItemStatus = ReportItemStatus.INFO
    detail: str | None = None


class Report(BaseModel):
    """A structured report with items and a summary."""

    title: str
    items: list[ReportItem] = Field(default_factory=list)
    summary: str | None = None

    @property
    def has_errors(self) -> bool:
        return any(i.status == ReportItemStatus.ERROR for i in self.items)

    @property
    def error_count(self) -> int:
        return sum(1 for i in self.items if i.status == ReportItemStatus.ERROR)

    @property
    def warning_count(self) -> int:
        return sum(1 for i in self.items if i.status == ReportItemStatus.WARNING)
