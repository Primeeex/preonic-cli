"""Random data generation service."""

from __future__ import annotations

import random
import secrets
import string
from typing import Any

from preonic.exceptions import CommandError

__all__ = [
    "RandomService",
]

_DEFAULT_CHARSET = string.ascii_letters + string.digits


class RandomService:
    """Generate random numbers, strings, bytes, and colors."""

    @staticmethod
    def number(
        min_val: int = 0,
        max_val: int = 100,
        count: int = 1,
    ) -> dict[str, Any]:
        """Generate random integers within a range."""
        if min_val > max_val:
            raise CommandError(f"min ({min_val}) must be <= max ({max_val}).")
        if count < 1 or count > 10000:
            raise CommandError("Count must be between 1 and 10000.")

        values = [secrets.randbelow(max_val - min_val + 1) + min_val for _ in range(count)]
        return {
            "numbers": values if count > 1 else values[0],
            "min": min_val,
            "max": max_val,
            "count": count,
        }

    @staticmethod
    def string(
        length: int = 16,
        charset: str | None = None,
        count: int = 1,
    ) -> dict[str, Any]:
        """Generate random strings from a character set."""
        if length < 1 or length > 10000:
            raise CommandError("Length must be between 1 and 10000.")
        if count < 1 or count > 10000:
            raise CommandError("Count must be between 1 and 10000.")

        cs = charset if charset is not None else _DEFAULT_CHARSET
        if not cs:
            raise CommandError("Charset must not be empty.")

        values = ["".join(secrets.choice(cs) for _ in range(length)) for _ in range(count)]
        return {
            "strings": values if count > 1 else values[0],
            "length": length,
            "charset_size": len(cs),
            "count": count,
        }

    @staticmethod
    def byt(length: int = 32) -> dict[str, Any]:
        """Generate random bytes."""
        if length < 1 or length > 100000:
            raise CommandError("Length must be between 1 and 100000.")

        data = secrets.token_bytes(length)
        return {
            "bytes": data.hex(),
            "length": length,
            "hex": data.hex(),
            "base64": __import__("base64").b64encode(data).decode("ascii"),
        }

    @staticmethod
    def color(fmt: str = "hex") -> dict[str, Any]:
        """Generate a random color."""
        r = random.randint(0, 255)
        g = random.randint(0, 255)
        b = random.randint(0, 255)

        fmt = fmt.lower()
        result: dict[str, Any] = {"rgb": f"rgb({r}, {g}, {b})", "r": r, "g": g, "b": b}

        if fmt == "hex" or fmt == "rgb":
            result["hex"] = f"#{r:02x}{g:02x}{b:02x}"
        elif fmt == "hsl":
            r_n, g_n, b_n = r / 255, g / 255, b / 255
            cmax = max(r_n, g_n, b_n)
            cmin = min(r_n, g_n, b_n)
            delta = cmax - cmin
            lightness: float = (cmax + cmin) / 2

            if delta == 0:
                hue: float = 0
                saturation: float = 0
            else:
                saturation = (
                    delta / (1 - abs(2 * lightness - 1)) if (1 - abs(2 * lightness - 1)) != 0 else 0
                )
                if cmax == r_n:
                    hue = 60 * (((g_n - b_n) / delta) % 6)
                elif cmax == g_n:
                    hue = 60 * (((b_n - r_n) / delta) + 2)
                else:
                    hue = 60 * (((r_n - g_n) / delta) + 4)
                if hue < 0:
                    hue += 360

            result["hsl"] = (
                f"hsl({round(hue)}, {round(saturation * 100)}%, {round(lightness * 100)}%)"
            )
            result["hex"] = f"#{r:02x}{g:02x}{b:02x}"
        else:
            raise CommandError(f"Unsupported color format: {fmt}. Use 'hex', 'rgb', or 'hsl'.")

        result["format"] = fmt
        return result
