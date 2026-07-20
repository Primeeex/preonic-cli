"""Diagnostic service — runs health checks and builds results.

Commands create a :class:`DiagnosticService`, register checks, run them,
and return the :class:`~preonic.models.diagnostics.DiagnosticResult` for
the CLI layer to render.
"""

from __future__ import annotations

import time
from collections.abc import Callable
from datetime import UTC, datetime

from preonic.log import get_logger
from preonic.models.diagnostics import (
    DiagnosticCheck,
    DiagnosticResult,
    DiagnosticSeverity,
    DiagnosticStatus,
)

__all__ = [
    "DiagnosticService",
]

log = get_logger(__name__)

CheckFunction = Callable[[], DiagnosticCheck]


class DiagnosticService:
    """Collects and runs diagnostic checks."""

    def __init__(self, title: str = "Diagnostics") -> None:
        self._title = title
        self._checks: list[CheckFunction] = []
        self._metadata: dict[str, str] = {}

    def register(self, check_fn: CheckFunction) -> None:
        """Register a check function."""
        self._checks.append(check_fn)

    def set_metadata(self, key: str, value: str) -> None:
        self._metadata[key] = value

    def run(self) -> DiagnosticResult:
        """Execute all registered checks and return the result."""
        result = DiagnosticResult(title=self._title, metadata=self._metadata)
        for check_fn in self._checks:
            start = time.monotonic()
            try:
                check = check_fn()
            except Exception as exc:
                check = DiagnosticCheck(
                    id=check_fn.__name__,
                    title=check_fn.__name__,
                    description=str(exc),
                    severity=DiagnosticSeverity.FAILURE,
                    status=DiagnosticStatus.FAIL,
                    detail=str(exc),
                )
            elapsed_ms = (time.monotonic() - start) * 1000
            check.duration_ms = elapsed_ms
            check.timestamp = datetime.now(tz=UTC)
            result.add_check(check)
        return result
