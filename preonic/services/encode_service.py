"""Encoding/decoding service — Base64, URL, and Hex."""

from __future__ import annotations

import binascii
import urllib.parse
from typing import Any

from preonic.exceptions import CommandError

__all__ = [
    "EncodeService",
]


class EncodeService:
    """Encode and decode text using common formats."""

    @staticmethod
    def base64_encode(text: str) -> dict[str, Any]:
        """Encode text to Base64."""
        import base64

        encoded = base64.b64encode(text.encode("utf-8")).decode("ascii")
        return {
            "encoded": encoded,
            "format": "base64",
            "input_length": len(text),
            "output_length": len(encoded),
        }

    @staticmethod
    def base64_decode(data: str) -> dict[str, Any]:
        """Decode Base64 data to text."""
        import base64

        try:
            decoded = base64.b64decode(data.strip()).decode("utf-8")
        except (binascii.Error, UnicodeDecodeError) as e:
            raise CommandError(f"Invalid Base64 data: {e}") from e
        return {
            "decoded": decoded,
            "format": "base64",
            "input_length": len(data),
            "output_length": len(decoded),
        }

    @staticmethod
    def url_encode(text: str) -> dict[str, Any]:
        """URL-encode text."""
        encoded = urllib.parse.quote(text, safe="")
        return {
            "encoded": encoded,
            "format": "url",
            "input_length": len(text),
            "output_length": len(encoded),
        }

    @staticmethod
    def url_decode(data: str) -> dict[str, Any]:
        """URL-decode data."""
        try:
            decoded = urllib.parse.unquote(data)
        except Exception as e:
            raise CommandError(f"Invalid URL-encoded data: {e}") from e
        return {
            "decoded": decoded,
            "format": "url",
            "input_length": len(data),
            "output_length": len(decoded),
        }

    @staticmethod
    def hex_encode(text: str) -> dict[str, Any]:
        """Encode text to hexadecimal."""
        encoded = text.encode("utf-8").hex()
        return {
            "encoded": encoded,
            "format": "hex",
            "input_length": len(text),
            "output_length": len(encoded),
        }

    @staticmethod
    def hex_decode(data: str) -> dict[str, Any]:
        """Decode hexadecimal data to text."""
        try:
            decoded = bytes.fromhex(data.strip()).decode("utf-8")
        except (ValueError, UnicodeDecodeError) as e:
            raise CommandError(f"Invalid hex data: {e}") from e
        return {
            "decoded": decoded,
            "format": "hex",
            "input_length": len(data),
            "output_length": len(decoded),
        }
