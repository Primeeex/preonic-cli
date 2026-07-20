"""Reusable diagnostic framework models.

Every command that performs health checks or system inspections builds a
list of :class:`DiagnosticCheck` objects and returns them in a
:class:`DiagnosticResult`.  The CLI layer then renders the result.
"""

from __future__ import annotations

from datetime import datetime  # noqa: TC003
from enum import StrEnum

from pydantic import BaseModel, Field

__all__ = [
    "DiagnosticCheck",
    "DiagnosticResult",
    "DiagnosticSeverity",
    "DiagnosticStatus",
]


class DiagnosticSeverity(StrEnum):
    """What kind of diagnostic this is."""

    CHECK = "check"
    WARNING = "warning"
    FAILURE = "failure"
    INFO = "info"


class DiagnosticStatus(StrEnum):
    """Outcome of a single diagnostic check."""

    PASS = "pass"
    WARN = "warn"
    FAIL = "fail"
    SKIP = "skip"


class DiagnosticCheck(BaseModel):
    """A single diagnostic check result."""

    id: str
    title: str
    description: str
    severity: DiagnosticSeverity = DiagnosticSeverity.CHECK
    status: DiagnosticStatus = DiagnosticStatus.SKIP
    recommendation: str | None = None
    detail: str | None = None
    duration_ms: float = 0.0
    timestamp: datetime | None = None


class DiagnosticResult(BaseModel):
    """Aggregated result from running a set of diagnostic checks."""

    title: str = "Diagnostics"
    checks: list[DiagnosticCheck] = Field(default_factory=list)
    metadata: dict[str, str] = Field(default_factory=dict)

    # ------------------------------------------------------------------
    # Aggregate helpers
    # ------------------------------------------------------------------

    @property
    def pass_count(self) -> int:
        return sum(1 for c in self.checks if c.status == DiagnosticStatus.PASS)

    @property
    def warn_count(self) -> int:
        return sum(1 for c in self.checks if c.status == DiagnosticStatus.WARN)

    @property
    def fail_count(self) -> int:
        return sum(1 for c in self.checks if c.status == DiagnosticStatus.FAIL)

    @property
    def skip_count(self) -> int:
        return sum(1 for c in self.checks if c.status == DiagnosticStatus.SKIP)

    @property
    def total_count(self) -> int:
        return len(self.checks)

    @property
    def all_passed(self) -> bool:
        return all(c.status == DiagnosticStatus.PASS for c in self.checks)

    @property
    def has_failures(self) -> bool:
        return self.fail_count > 0

    @property
    def summary_line(self) -> str:
        parts: list[str] = []
        if self.pass_count:
            parts.append(f"{self.pass_count} passed")
        if self.warn_count:
            parts.append(f"{self.warn_count} warnings")
        if self.fail_count:
            parts.append(f"{self.fail_count} failed")
        if self.skip_count:
            parts.append(f"{self.skip_count} skipped")
        return ", ".join(parts) if parts else "no checks run"

    def add_check(self, check: DiagnosticCheck) -> None:
        """Append a check to the result."""
        self.checks.append(check)
