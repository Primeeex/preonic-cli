"""Scheduler service — persistent job storage with cron and one-time execution."""

from __future__ import annotations

import contextlib
import fcntl
import json
import secrets
import subprocess
from datetime import UTC, datetime
from pathlib import Path
from typing import TYPE_CHECKING, Any, TypeVar

from preonic.exceptions import CommandError
from preonic.utils.paths import ensure_dir

if TYPE_CHECKING:
    from collections.abc import Callable

__all__ = [
    "SchedulerService",
]

_MAX_HISTORY = 10
_DEFAULT_TIMEOUT = 30
_T = TypeVar("_T")


class SchedulerService:
    """Manage scheduled jobs backed by a JSON file."""

    _path: Path

    def __init__(self, path: Path | None = None) -> None:
        if path is None:
            path = ensure_dir(Path.home() / ".config" / "preonic") / "scheduler.json"
        self._path = path

    # ── persistence ─────────────────────────────────────────────────────

    def _load(self) -> dict[str, Any]:
        if not self._path.exists():
            return {"jobs": {}}
        try:
            loaded: dict[str, Any] = json.loads(self._path.read_text(encoding="utf-8"))
            return loaded
        except (json.JSONDecodeError, OSError) as exc:
            raise CommandError(f"Failed to read scheduler data: {exc}") from exc

    def _save(self, data: dict[str, Any]) -> None:
        self._path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self._path.with_suffix(".tmp")
        try:
            tmp.write_text(json.dumps(data, indent=2, default=str), encoding="utf-8")
            tmp.replace(self._path)
        except OSError as exc:
            raise CommandError(f"Failed to write scheduler data: {exc}") from exc

    def _with_lock(self, fn: Callable[[], _T]) -> _T:
        self._path.parent.mkdir(parents=True, exist_ok=True)
        lock_path = self._path.with_suffix(".lock")
        try:
            lock_fd = lock_path.open("a+")
            try:
                fcntl.flock(lock_fd, fcntl.LOCK_EX)
                try:
                    return fn()
                finally:
                    fcntl.flock(lock_fd, fcntl.LOCK_UN)
            finally:
                lock_fd.close()
        except OSError as exc:
            raise CommandError(f"Failed to acquire file lock: {exc}") from exc

    # ── cron parsing ────────────────────────────────────────────────────

    @staticmethod
    def _parse_cron_field(field: str, lo: int, hi: int) -> set[int]:
        values: set[int] = set()
        for part in field.split(","):
            if "/" in part:
                base, step_s = part.split("/", 1)
                step = int(step_s)
                if step < 1:
                    raise CommandError(f"Invalid cron step: {step}")
                start = lo if base == "*" else int(base)
                values.update(range(start, hi + 1, step))
            elif part == "*":
                values.update(range(lo, hi + 1))
            elif "-" in part:
                a, b = part.split("-", 1)
                values.update(range(int(a), int(b) + 1))
            else:
                values.add(int(part))
        return values

    @classmethod
    def validate_cron(cls, cron_expr: str) -> None:
        """Validate a 5-field cron expression."""
        fields = cron_expr.split()
        if len(fields) != 5:
            raise CommandError(
                f"Cron expression must have 5 fields, got {len(fields)}: '{cron_expr}'"
            )
        ranges = [(0, 59), (0, 23), (1, 31), (1, 12), (0, 6)]
        names = ["minute", "hour", "day", "month", "weekday"]
        for field, (lo, hi), name in zip(fields, ranges, names, strict=True):
            try:
                cls._parse_cron_field(field, lo, hi)
            except (ValueError, CommandError) as exc:
                raise CommandError(f"Invalid cron {name} field '{field}': {exc}") from exc

    @classmethod
    def next_cron_run(cls, cron_expr: str, after: datetime | None = None) -> datetime:
        """Compute the next run time for a cron expression after *after*."""
        if after is None:
            after = datetime.now(tz=UTC)
        fields = cron_expr.split()
        minutes = cls._parse_cron_field(fields[0], 0, 59)
        hours = cls._parse_cron_field(fields[1], 0, 23)
        days = cls._parse_cron_field(fields[2], 1, 31)
        months = cls._parse_cron_field(fields[3], 1, 12)
        weekdays = cls._parse_cron_field(fields[4], 0, 6)

        candidate = after.replace(second=0, microsecond=0)
        candidate = candidate.replace(
            minute=candidate.minute + 1 if candidate.minute < 59 else 0,
            hour=(candidate.hour + 1) if candidate.minute == 59 else candidate.hour,
        )
        if candidate.hour == 0 and candidate.minute == 0:
            candidate = candidate.replace(
                day=candidate.day + 1 if candidate.day < 28 else candidate.day
            )

        for _ in range(525_600):  # max one year of minutes
            if (
                candidate.minute in minutes
                and candidate.hour in hours
                and candidate.day in days
                and candidate.month in months
                and candidate.weekday() in weekdays
            ):
                return candidate
            candidate = candidate.replace(
                minute=candidate.minute + 1 if candidate.minute < 59 else 0,
            )
            if candidate.minute == 0:
                candidate = candidate.replace(
                    hour=candidate.hour + 1 if candidate.hour < 23 else 0,
                )
                if candidate.hour == 0:
                    candidate = candidate.replace(
                        day=candidate.day + 1 if candidate.day < 28 else candidate.day,
                    )

        raise CommandError("Could not compute next cron run within one year")

    # ── public API ──────────────────────────────────────────────────────

    def list_jobs(self) -> list[dict[str, Any]]:
        """Return all stored jobs."""
        data = self._load()
        return list(data.get("jobs", {}).values())

    def add_job(
        self,
        command: str,
        cron_expr: str | None,
        *,
        name: str = "",
        once: bool = False,
    ) -> dict[str, Any]:
        """Add a new job and return it."""
        if once:
            schedule_type = "once"
            cron_field = "once"
            next_run = datetime.now(tz=UTC).isoformat()
        elif cron_expr is not None:
            self.validate_cron(cron_expr)
            schedule_type = "cron"
            cron_field = cron_expr
            next_run = self.next_cron_run(cron_expr).isoformat()
        else:
            raise CommandError("Provide --cron or --once to specify a schedule")

        job_id = secrets.token_hex(8)
        job: dict[str, Any] = {
            "id": job_id,
            "name": name or command,
            "command": command,
            "schedule": schedule_type,
            "cron_expr": cron_field,
            "next_run": next_run,
            "enabled": True,
            "last_run": None,
            "history": [],
        }

        def _do() -> dict[str, Any]:
            data = self._load()
            data.setdefault("jobs", {})[job_id] = job
            self._save(data)
            return job

        return self._with_lock(_do)

    def remove_job(self, job_id: str) -> bool:
        """Remove a job by ID. Returns True if found and removed."""

        def _do() -> bool:
            data = self._load()
            jobs = data.get("jobs", {})
            if job_id not in jobs:
                return False
            del jobs[job_id]
            self._save(data)
            return True

        return self._with_lock(_do)

    def run_job(self, job_id: str) -> dict[str, Any]:
        """Execute a job immediately and record the result."""

        def _do() -> dict[str, Any]:
            data = self._load()
            jobs = data.get("jobs", {})
            if job_id not in jobs:
                raise CommandError(f"Job not found: {job_id}")
            job: dict[str, Any] = jobs[job_id]

            now_iso = datetime.now(tz=UTC).isoformat()
            try:
                result = subprocess.run(
                    job["command"],
                    shell=True,
                    capture_output=True,
                    text=True,
                    timeout=_DEFAULT_TIMEOUT,
                )
                status = "success" if result.returncode == 0 else "error"
                output = result.stdout + result.stderr
            except subprocess.TimeoutExpired:
                status = "error"
                output = f"Timed out after {_DEFAULT_TIMEOUT}s"
            except OSError as exc:
                status = "error"
                output = str(exc)

            entry: dict[str, Any] = {
                "status": status,
                "output": output[:2000],
                "timestamp": now_iso,
            }

            history: list[dict[str, Any]] = job.get("history", [])
            history.append(entry)
            if len(history) > _MAX_HISTORY:
                history = history[-_MAX_HISTORY:]

            job["last_run"] = now_iso
            job["history"] = history

            if job["schedule"] == "cron" and job.get("cron_expr", "") != "once":
                with contextlib.suppress(CommandError):
                    job["next_run"] = self.next_cron_run(
                        job["cron_expr"], datetime.now(tz=UTC)
                    ).isoformat()

            self._save(data)
            return job

        return self._with_lock(_do)

    def toggle_job(self, job_id: str, enabled: bool) -> dict[str, Any]:
        """Enable or disable a job."""

        def _do() -> dict[str, Any]:
            data = self._load()
            jobs = data.get("jobs", {})
            if job_id not in jobs:
                raise CommandError(f"Job not found: {job_id}")
            target: dict[str, Any] = jobs[job_id]
            target["enabled"] = enabled
            self._save(data)
            return target

        return self._with_lock(_do)

    def get_history(self, job_id: str | None = None) -> list[dict[str, Any]]:
        """Return execution history, optionally filtered to a specific job."""
        data = self._load()
        jobs = data.get("jobs", {})

        if job_id is not None:
            if job_id not in jobs:
                raise CommandError(f"Job not found: {job_id}")
            history = list(jobs[job_id].get("history", []))
            for entry in history:
                entry["job_id"] = job_id
            return history

        all_history: list[dict[str, Any]] = []
        for jid, job in jobs.items():
            for entry in job.get("history", []):
                all_history.append({**entry, "job_id": jid})
        all_history.sort(key=lambda e: e.get("timestamp", ""), reverse=True)
        return all_history
