"""Time and timezone service."""

from __future__ import annotations

import datetime
import time
import zoneinfo
from typing import Any

from preonic.exceptions import CommandError

__all__ = [
    "TimeService",
]


class TimeService:
    """Work with dates, times, timezones, and countdowns."""

    @staticmethod
    def now() -> dict[str, Any]:
        """Return the current datetime in multiple formats."""
        dt = datetime.datetime.now(datetime.UTC)
        local_dt = datetime.datetime.now().astimezone()
        return {
            "iso": dt.isoformat(),
            "unix": int(dt.timestamp()),
            "unix_ms": int(dt.timestamp() * 1000),
            "utc": dt.strftime("%Y-%m-%d %H:%M:%S UTC"),
            "local": local_dt.strftime("%Y-%m-%d %H:%M:%S %Z"),
            "date": dt.strftime("%Y-%m-%d"),
            "time": dt.strftime("%H:%M:%S"),
            "day_of_week": dt.strftime("%A"),
            "iso_week": dt.isocalendar()[1],
        }

    @staticmethod
    def unix(timestamp: float | None = None) -> dict[str, Any]:
        """Convert a Unix timestamp to datetime or get current time info."""
        if timestamp is None:
            timestamp = time.time()
        try:
            dt = datetime.datetime.fromtimestamp(timestamp, tz=datetime.UTC)
        except (OSError, ValueError) as e:
            raise CommandError(f"Invalid timestamp: {e}") from e
        return {
            "timestamp": timestamp,
            "iso": dt.isoformat(),
            "utc": dt.strftime("%Y-%m-%d %H:%M:%S UTC"),
            "date": dt.strftime("%Y-%m-%d"),
            "time": dt.strftime("%H:%M:%S"),
            "day_of_week": dt.strftime("%A"),
        }

    @staticmethod
    def convert(
        dt: str,
        from_tz: str = "UTC",
        to_tz: str = "UTC",
    ) -> dict[str, Any]:
        """Convert a datetime string between timezones."""
        try:
            source_tz = zoneinfo.ZoneInfo(from_tz)
        except (KeyError, ValueError):
            raise CommandError(f"Invalid source timezone: {from_tz}") from None
        try:
            target_tz = zoneinfo.ZoneInfo(to_tz)
        except (KeyError, ValueError):
            raise CommandError(f"Invalid target timezone: {to_tz}") from None

        try:
            naive = datetime.datetime.fromisoformat(dt)
        except ValueError:
            raise CommandError(f"Invalid datetime format: {dt}") from None

        if naive.tzinfo is None:
            aware = naive.replace(tzinfo=source_tz)
        else:
            aware = naive.astimezone(source_tz)

        converted = aware.astimezone(target_tz)
        return {
            "original": dt,
            "from_tz": from_tz,
            "to_tz": to_tz,
            "converted": converted.isoformat(),
            "converted_utc": converted.astimezone(datetime.UTC).isoformat(),
            "unix": int(converted.timestamp()),
        }

    @staticmethod
    def timezones(search: str | None = None) -> list[str]:
        """List available timezones, optionally filtered by search term."""
        zones = sorted(zoneinfo.available_timezones())
        if search:
            search_lower = search.lower()
            zones = [z for z in zones if search_lower in z.lower()]
        return zones

    @staticmethod
    def countdown(target: str) -> dict[str, Any]:
        """Calculate time remaining until a target datetime."""
        try:
            target_dt = datetime.datetime.fromisoformat(target)
        except ValueError:
            raise CommandError(f"Invalid target datetime: {target}") from None

        if target_dt.tzinfo is None:
            target_dt = target_dt.replace(tzinfo=datetime.UTC)

        now = datetime.datetime.now(datetime.UTC)
        delta = target_dt - now
        total_seconds = int(delta.total_seconds())
        is_past = total_seconds < 0
        total_seconds = abs(total_seconds)

        days = total_seconds // 86400
        hours = (total_seconds % 86400) // 3600
        minutes = (total_seconds % 3600) // 60
        seconds = total_seconds % 60

        return {
            "target": target,
            "is_past": is_past,
            "days": days,
            "hours": hours,
            "minutes": minutes,
            "seconds": seconds,
            "total_seconds": total_seconds if not is_past else -total_seconds,
            "human": f"{'-' if is_past else ''}{days}d {hours}h {minutes}m {seconds}s",
        }
