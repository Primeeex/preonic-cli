"""Centralized input validation utilities.

Every validator returns a :class:`~preonic.models.validation.ValidationResult`
so callers can inspect structured output rather than catching exceptions.
"""

from __future__ import annotations

import json
import re
import socket
from pathlib import Path

import yaml

from preonic.models.validation import ValidationResult

__all__ = [
    "validate_archive_format",
    "validate_directory",
    "validate_file",
    "validate_file_exists",
    "validate_hostname",
    "validate_image_format",
    "validate_ip_address",
    "validate_json",
    "validate_port",
    "validate_url",
    "validate_yaml",
]

_IMAGE_EXTENSIONS: frozenset[str] = frozenset(
    {".png", ".jpg", ".jpeg", ".gif", ".bmp", ".tiff", ".tif", ".webp", ".svg", ".ico", ".avif"}
)

_ARCHIVE_EXTENSIONS: frozenset[str] = frozenset(
    {
        ".zip",
        ".tar",
        ".tar.gz",
        ".tgz",
        ".tar.bz2",
        ".tbz2",
        ".tar.xz",
        ".txz",
        ".gz",
        ".bz2",
        ".xz",
        ".7z",
        ".rar",
    }
)


def validate_file(path: str | Path, *, must_exist: bool = True) -> ValidationResult:
    """Validate that *path* points to a regular file."""
    p = Path(path)
    if must_exist and not p.exists():
        return ValidationResult.fail(f"File does not exist: {p}")
    if p.exists() and p.is_dir():
        return ValidationResult.fail(f"Expected a file, got a directory: {p}")
    return ValidationResult.ok(f"Valid file: {p}")


def validate_file_exists(path: str | Path) -> ValidationResult:
    """Validate that *path* exists and is readable."""
    p = Path(path)
    if not p.exists():
        return ValidationResult.fail(f"File does not exist: {p}")
    if not p.is_file():
        return ValidationResult.fail(f"Not a regular file: {p}")
    return ValidationResult.ok(str(p))


def validate_directory(path: str | Path, *, must_exist: bool = True) -> ValidationResult:
    """Validate that *path* points to a directory."""
    p = Path(path)
    if must_exist and not p.exists():
        return ValidationResult.fail(f"Directory does not exist: {p}")
    if p.exists() and not p.is_dir():
        return ValidationResult.fail(f"Expected a directory, got a file: {p}")
    return ValidationResult.ok(f"Valid directory: {p}")


def validate_url(url: str) -> ValidationResult:
    """Validate a URL string (http/https)."""
    pattern = re.compile(
        r"^https?://"
        r"(?:(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\.)+(?:[A-Z]{2,6}\.?|[A-Z0-9-]{2,}\.?)|"
        r"localhost|"
        r"\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})"
        r"(?::\d+)?"
        r"(?:/?|[/?]\S+)$",
        re.IGNORECASE,
    )
    if not pattern.match(url):
        return ValidationResult.fail(f"Invalid URL: {url}")
    return ValidationResult.ok(f"Valid URL: {url}")


def validate_port(port: int | str) -> ValidationResult:
    """Validate a port number (1-65535)."""
    try:
        port_int = int(port)
    except (ValueError, TypeError):
        return ValidationResult.fail(f"Port is not a valid integer: {port}")
    if port_int < 1 or port_int > 65535:
        return ValidationResult.fail(f"Port must be between 1 and 65535, got {port_int}")
    return ValidationResult.ok(f"Valid port: {port_int}")


def validate_ip_address(ip: str) -> ValidationResult:
    """Validate an IPv4 or IPv6 address."""
    try:
        socket.inet_pton(socket.AF_INET, ip)
        return ValidationResult.ok(f"Valid IPv4: {ip}")
    except OSError:
        pass
    try:
        socket.inet_pton(socket.AF_INET6, ip)
        return ValidationResult.ok(f"Valid IPv6: {ip}")
    except OSError:
        pass
    return ValidationResult.fail(f"Invalid IP address: {ip}")


def validate_hostname(hostname: str) -> ValidationResult:
    """Validate a DNS hostname."""
    if not hostname:
        return ValidationResult.fail("Hostname is empty")
    if len(hostname) > 253:
        return ValidationResult.fail("Hostname exceeds 253 characters")
    pattern = re.compile(
        r"^(?!-)[A-Z\d-]{1,63}(?<!-)(\.[A-Z\d-]{1,63})*$",
        re.IGNORECASE,
    )
    if not pattern.match(hostname):
        return ValidationResult.fail(f"Invalid hostname: {hostname}")
    return ValidationResult.ok(f"Valid hostname: {hostname}")


def validate_json(text: str) -> ValidationResult:
    """Validate that *text* is parseable JSON."""
    try:
        json.loads(text)
    except json.JSONDecodeError as exc:
        return ValidationResult.fail(f"Invalid JSON: {exc}")
    return ValidationResult.ok("Valid JSON")


def validate_yaml(text: str) -> ValidationResult:
    """Validate that *text* is parseable YAML."""
    try:
        yaml.safe_load(text)
    except yaml.YAMLError as exc:
        return ValidationResult.fail(f"Invalid YAML: {exc}")
    return ValidationResult.ok("Valid YAML")


def validate_image_format(path: str | Path) -> ValidationResult:
    """Validate that *path* has a recognized image extension."""
    p = Path(path)
    if p.suffix.lower() not in _IMAGE_EXTENSIONS:
        return ValidationResult.fail(
            f"Unrecognized image format: {p.suffix!r}",
            f"Supported: {', '.join(sorted(_IMAGE_EXTENSIONS))}",
        )
    return ValidationResult.ok(f"Recognized image format: {p.suffix}")


def validate_archive_format(path: str | Path) -> ValidationResult:
    """Validate that *path* has a recognized archive extension."""
    p = Path(path)
    suffix = p.suffix.lower()
    name_lower = p.name.lower()
    for ext in _ARCHIVE_EXTENSIONS:
        if name_lower.endswith(ext):
            return ValidationResult.ok(f"Recognized archive format: {ext}")
    return ValidationResult.fail(
        f"Unrecognized archive format: {suffix!r}",
        f"Supported: {', '.join(sorted(_ARCHIVE_EXTENSIONS))}",
    )
