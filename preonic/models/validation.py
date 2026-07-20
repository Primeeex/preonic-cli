"""Validation result models."""

from __future__ import annotations

from pydantic import BaseModel, Field

__all__ = [
    "ValidationResult",
]


class ValidationResult(BaseModel):
    """Structured result from a validation check."""

    valid: bool
    message: str | None = None
    errors: list[str] = Field(default_factory=list)

    @classmethod
    def ok(cls, message: str | None = None) -> ValidationResult:
        return cls(valid=True, message=message)

    @classmethod
    def fail(cls, *errors: str) -> ValidationResult:
        return cls(valid=False, errors=list(errors))

    @classmethod
    def fail_with_message(cls, message: str, *errors: str) -> ValidationResult:
        return cls(valid=False, message=message, errors=list(errors))
