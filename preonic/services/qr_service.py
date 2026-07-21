"""QR code generation and decoding service."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from preonic.exceptions import CommandError

__all__ = [
    "QRService",
]


class QRService:
    """Generate and decode QR codes."""

    @staticmethod
    def generate(
        text: str,
        output: str | Path = "qrcode.png",
        size: int = 10,
        error_correction: str = "M",
    ) -> dict[str, Any]:
        """Generate a QR code image."""
        try:
            import qrcode
        except ImportError:
            raise CommandError(
                "qrcode is required. Install with: pip install qrcode[pil]"
            ) from None

        ec_map = {
            "L": qrcode.constants.ERROR_CORRECT_L,
            "M": qrcode.constants.ERROR_CORRECT_M,
            "Q": qrcode.constants.ERROR_CORRECT_Q,
            "H": qrcode.constants.ERROR_CORRECT_H,
        }
        ec_level = ec_map.get(error_correction.upper())
        if ec_level is None:
            raise CommandError(
                f"Invalid error correction level: {error_correction}. Use L, M, Q, or H."
            )

        qr = qrcode.QRCode(
            version=None,
            error_correction=ec_level,
            box_size=size,
            border=4,
        )
        qr.add_data(text)
        qr.make(fit=True)

        try:
            img = qr.make_image(fill_color="black", back_color="white")
        except Exception as e:
            raise CommandError(f"Failed to generate QR image: {e}") from e

        out_path = Path(output)
        try:
            img.save(str(out_path))
        except Exception as e:
            raise CommandError(f"Failed to save QR image: {e}") from e

        return {
            "file": str(out_path),
            "text": text,
            "size": size,
            "error_correction": error_correction.upper(),
            "version": qr.version,
            "modules": qr.modules_count,
        }

    @staticmethod
    def decode(image_path: str | Path) -> dict[str, Any]:
        """Decode a QR code from an image file."""
        try:
            from PIL import Image
        except ImportError:
            raise CommandError("Pillow is required. Install with: pip install Pillow") from None

        try:
            from pyzbar import pyzbar
        except ImportError as e:
            if "zbar" in str(e).lower():
                raise CommandError(
                    "zbar shared library not found. Install with:\n"
                    "  Ubuntu/Debian: sudo apt install libzbar0\n"
                    "  Fedora: sudo dnf install zbar\n"
                    "  macOS: brew install zbar\n"
                    "  Windows: pyzbar includes the DLL, or choco install zbar"
                ) from e
            raise CommandError(
                "pyzbar is required for decoding. Install with: pip install pyzbar"
            ) from None

        p = Path(image_path)
        if not p.exists():
            raise CommandError(f"Image not found: {image_path}")

        try:
            img = Image.open(str(p))
        except Exception as e:
            raise CommandError(f"Failed to open image: {e}") from e

        decoded_objects = pyzbar.decode(img)
        if not decoded_objects:
            return {
                "file": str(p),
                "data": [],
                "count": 0,
                "error": "No QR codes found in image",
            }

        results: list[dict[str, Any]] = []
        for obj in decoded_objects:
            results.append(
                {
                    "data": obj.data.decode("utf-8"),
                    "type": obj.type,
                    "rect": {
                        "left": obj.rect.left,
                        "top": obj.rect.top,
                        "width": obj.rect.width,
                        "height": obj.rect.height,
                    },
                }
            )

        return {
            "file": str(p),
            "data": results if len(results) > 1 else results[0],
            "count": len(results),
        }
