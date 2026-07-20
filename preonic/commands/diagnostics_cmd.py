"""Diagnostics command — run the diagnostic framework as a standalone tool."""

from __future__ import annotations

import json
import os
import platform
import shutil
import sys

import typer

from preonic.core.context import get_context
from preonic.formatters.output import console
from preonic.models.diagnostics import DiagnosticCheck, DiagnosticSeverity, DiagnosticStatus

app = typer.Typer(
    invoke_without_command=True,
    help="Run the diagnostic framework.",
)


def _make_check(
    check_id: str,
    title: str,
    status: DiagnosticStatus,
    description: str = "",
    *,
    severity: DiagnosticSeverity = DiagnosticSeverity.CHECK,
    recommendation: str | None = None,
    detail: str | None = None,
) -> DiagnosticCheck:
    return DiagnosticCheck(
        id=check_id,
        title=title,
        description=description or title,
        severity=severity,
        status=status,
        recommendation=recommendation,
        detail=detail,
    )


def _run_checks() -> list[DiagnosticCheck]:
    checks: list[DiagnosticCheck] = []

    py_ver = f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"
    checks.append(
        _make_check(
            "python_version",
            "Python version",
            DiagnosticStatus.PASS if sys.version_info >= (3, 12) else DiagnosticStatus.FAIL,
            f"{py_ver} ({platform.python_implementation()})",
        )
    )

    import importlib.metadata

    for name in ("typer", "rich", "pydantic"):
        try:
            ver = importlib.metadata.version(name)
            checks.append(
                _make_check(f"dep_{name}", f"Dependency: {name}", DiagnosticStatus.PASS, ver)
            )
        except importlib.metadata.PackageNotFoundError:
            checks.append(
                _make_check(
                    f"dep_{name}",
                    f"Dependency: {name}",
                    DiagnosticStatus.FAIL,
                    "not installed",
                    recommendation=f"pip install {name}",
                )
            )

    from preonic.utils.paths import get_cache_dir, get_config_dir

    for label, path_fn in [
        ("Config directory", get_config_dir),
        ("Cache directory", get_cache_dir),
    ]:
        p = path_fn()
        exists = p.exists()
        readable = os.access(p, os.R_OK) if exists else False
        writable = os.access(p, os.W_OK) if exists else False
        status = (
            DiagnosticStatus.PASS if (exists and readable and writable) else DiagnosticStatus.WARN
        )
        checks.append(
            _make_check(
                label.lower().replace(" ", "_"),
                label,
                status,
                str(p),
            )
        )

    has_color = os.environ.get("COLORTERM", "").lower() in ("truecolor", "24bit")
    checks.append(
        _make_check(
            "color_support",
            "Color support",
            DiagnosticStatus.PASS if has_color else DiagnosticStatus.WARN,
        )
    )

    encoding = getattr(sys.stdout, "encoding", "") or ""
    has_unicode = encoding.lower() in ("utf-8", "utf8")
    checks.append(
        _make_check(
            "unicode_support",
            "Unicode support",
            DiagnosticStatus.PASS if has_unicode else DiagnosticStatus.WARN,
        )
    )

    free = shutil.disk_usage("/").free / (1024**3)
    checks.append(
        _make_check(
            "disk_space",
            "Disk space",
            DiagnosticStatus.PASS if free > 1 else DiagnosticStatus.WARN,
            f"{free:.1f} GB free",
        )
    )

    return checks


@app.callback(invoke_without_command=True)
def diagnostics(
    ctx: typer.Context,
) -> None:
    """Run the reusable diagnostic framework and display results."""
    obj = get_context(ctx)
    checks = _run_checks()

    pass_count = sum(1 for c in checks if c.status == DiagnosticStatus.PASS)
    warn_count = sum(1 for c in checks if c.status == DiagnosticStatus.WARN)
    fail_count = sum(1 for c in checks if c.status == DiagnosticStatus.FAIL)

    if obj.json_mode:
        output = {
            "checks": [c.model_dump() for c in checks],
            "pass_count": pass_count,
            "warn_count": warn_count,
            "fail_count": fail_count,
        }
        console.print(json.dumps(output, indent=2, default=str))
    else:
        from rich.table import Table
        from rich.text import Text

        table = Table(show_header=True, header_style="bold")
        table.add_column("Check")
        table.add_column("Status", justify="center")
        table.add_column("Detail")

        for check in checks:
            if check.status == DiagnosticStatus.PASS:
                icon = Text("PASS", style="bold green")
            elif check.status == DiagnosticStatus.FAIL:
                icon = Text("FAIL", style="bold red")
            elif check.status == DiagnosticStatus.WARN:
                icon = Text("WARN", style="bold yellow")
            else:
                icon = Text("SKIP", style="blue")

            table.add_row(check.title, icon, check.detail or check.description)

        console.print(table)
        console.print()

        summary = f"{pass_count} passed, {warn_count} warnings, {fail_count} failed"
        if fail_count:
            console.print(f"[bold red]{summary}[/]")
            raise typer.Exit(code=1)
        else:
            console.print(f"[bold green]{summary}[/]")
