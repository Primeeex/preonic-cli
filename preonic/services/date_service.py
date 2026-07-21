"""Date utilities service."""

from __future__ import annotations

import calendar
import datetime
from typing import Any

from preonic.exceptions import CommandError

__all__ = [
    "DateService",
]


def _parse_date(date_str: str) -> datetime.date:
    """Parse an ISO-format date string (YYYY-MM-DD)."""
    try:
        return datetime.date.fromisoformat(date_str)
    except ValueError:
        raise CommandError(f"Invalid date format (expected YYYY-MM-DD): {date_str}") from None


def _date_info(d: datetime.date) -> dict[str, Any]:
    """Build a standard date-info dict for a given date."""
    return {
        "date": d.isoformat(),
        "day_of_week": d.strftime("%A"),
        "day_of_year": d.timetuple().tm_yday,
        "iso_format": d.isoformat(),
        "unix_timestamp": int(datetime.datetime(d.year, d.month, d.day).timestamp()),
        "week_number": d.isocalendar()[1],
    }


class DateService:
    """Date calculations and calendar utilities."""

    @staticmethod
    def today() -> dict[str, Any]:
        """Return current date info."""
        return _date_info(datetime.date.today())

    @staticmethod
    def tomorrow() -> dict[str, Any]:
        """Return tomorrow's date info."""
        return _date_info(datetime.date.today() + datetime.timedelta(days=1))

    @staticmethod
    def yesterday() -> dict[str, Any]:
        """Return yesterday's date info."""
        return _date_info(datetime.date.today() - datetime.timedelta(days=1))

    @staticmethod
    def calendar(month: int | None = None, year: int | None = None) -> dict[str, Any]:
        """Return a calendar grid for the given month/year (defaults to current)."""
        today = datetime.date.today()
        m = month if month is not None else today.month
        y = year if year is not None else today.year

        if not 1 <= m <= 12:
            raise CommandError(f"Month must be between 1 and 12, got {m}")

        cal = calendar.TextCalendar(firstweekday=0)
        text = cal.formatmonth(y, m)

        return {
            "month": m,
            "year": y,
            "month_name": datetime.date(y, m, 1).strftime("%B"),
            "days_in_month": calendar.monthrange(y, m)[1],
            "calendar_text": text.rstrip("\n"),
        }

    @staticmethod
    def weekday(date_str: str | None = None) -> dict[str, Any]:
        """Return day-of-week info for *date_str* (default today)."""
        d = _parse_date(date_str) if date_str else datetime.date.today()
        info = _date_info(d)
        info["is_weekend"] = d.weekday() >= 5
        return info

    @staticmethod
    def add(
        date_str: str,
        days: int = 0,
        months: int = 0,
        years: int = 0,
    ) -> dict[str, Any]:
        """Add the given time to a date."""
        d = _parse_date(date_str)

        day = d.day
        month = d.month + months
        year = d.year + years + (month - 1) // 12
        month = (month - 1) % 12 + 1

        last_day = calendar.monthrange(year, month)[1]
        day = min(day, last_day)

        result = datetime.date(year, month, day) + datetime.timedelta(days=days)

        info = _date_info(result)
        info["original"] = d.isoformat()
        info["added"] = {"days": days, "months": months, "years": years}
        return info

    @staticmethod
    def subtract(
        date_str: str,
        days: int = 0,
        months: int = 0,
        years: int = 0,
    ) -> dict[str, Any]:
        """Subtract the given time from a date."""
        return DateService.add(date_str, days=-days, months=-months, years=-years)

    @staticmethod
    def diff(date_a: str, date_b: str) -> dict[str, Any]:
        """Calculate the difference between two dates."""
        d_a = _parse_date(date_a)
        d_b = _parse_date(date_b)

        delta = d_b - d_a
        total_days = abs(delta.days)

        # Approximate month/year counts
        months = (d_b.year - d_a.year) * 12 + (d_b.month - d_a.month)
        if d_b.day < d_a.day:
            months -= 1
        years = months // 12
        months = months % 12
        weeks = total_days // 7

        return {
            "date_a": d_a.isoformat(),
            "date_b": d_b.isoformat(),
            "days": total_days,
            "weeks": weeks,
            "months": months,
            "years": years,
            "is_past": d_a > d_b,
        }
