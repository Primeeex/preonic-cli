"""Configuration data models."""

from __future__ import annotations

from pydantic import BaseModel, Field

__all__ = [
    "Config",
    "LoggingConfig",
    "OutputConfig",
    "UpdateConfig",
]


class LoggingConfig(BaseModel):
    """Logging preferences."""

    level: str = "WARNING"
    file: str | None = None
    max_size_mb: int = 10
    backup_count: int = 3


class OutputConfig(BaseModel):
    """Output display preferences."""

    color: bool = True
    json_mode: bool = Field(default=False, alias="json")
    verbose: bool = False
    quiet: bool = False

    model_config = {"extra": "forbid", "populate_by_name": True}


class UpdateConfig(BaseModel):
    """Update-checking preferences."""

    check: bool = True
    last_checked: str | None = None


class Config(BaseModel):
    """Root configuration model.

    Precedence order: CLI flags > environment variables > config file > defaults.
    """

    version: int = 1
    logging: LoggingConfig = Field(default_factory=LoggingConfig)
    output: OutputConfig = Field(default_factory=OutputConfig)
    update: UpdateConfig = Field(default_factory=UpdateConfig)

    model_config = {"extra": "forbid"}
