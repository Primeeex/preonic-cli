"""Expanded doctor command with comprehensive system checks."""

from __future__ import annotations

import json
import os
import platform
import shutil
import sys
from typing import Annotated

import typer

from preonic.core.context import get_context
from preonic.formatters.output import console
from preonic.models.diagnostics import DiagnosticCheck, DiagnosticSeverity, DiagnosticStatus

app = typer.Typer(
    invoke_without_command=True,
    help="Check system health and diagnose configuration issues.",
)


# ------------------------------------------------------------------
# Individual check functions
# ------------------------------------------------------------------


def _check_python_version() -> DiagnosticCheck:
    ok = sys.version_info >= (3, 12)
    return DiagnosticCheck(
        id="python_version",
        title="Python version >= 3.12",
        description=f"Running {sys.version.split()[0]} ({platform.python_implementation()})",
        severity=DiagnosticSeverity.CHECK,
        status=DiagnosticStatus.PASS if ok else DiagnosticStatus.FAIL,
        recommendation="Upgrade to Python 3.12 or later" if ok else None,
    )


def _check_required_deps() -> DiagnosticCheck:
    deps = [("typer", "typer"), ("rich", "rich"), ("pydantic", "pydantic"), ("yaml", "yaml")]
    missing = []
    versions = {}
    for display, mod_name in deps:
        try:
            mod = __import__(mod_name)
            versions[display] = getattr(mod, "__version__", "installed")
        except ImportError:
            missing.append(display)

    if missing:
        return DiagnosticCheck(
            id="required_deps",
            title="Required dependencies",
            description=f"Missing: {', '.join(missing)}",
            severity=DiagnosticSeverity.FAILURE,
            status=DiagnosticStatus.FAIL,
            recommendation=f"Install missing packages: pip install {' '.join(missing)}",
        )
    detail = ", ".join(f"{k}={v}" for k, v in versions.items())
    return DiagnosticCheck(
        id="required_deps",
        title="Required dependencies",
        description=detail,
        severity=DiagnosticSeverity.CHECK,
        status=DiagnosticStatus.PASS,
    )


def _check_config_validity() -> DiagnosticCheck:
    from preonic.services.configuration import ConfigurationService

    result = ConfigurationService.validate_config()
    return DiagnosticCheck(
        id="config_validity",
        title="Configuration validity",
        description=result.message or "; ".join(result.errors) if result.errors else "Valid",
        severity=DiagnosticSeverity.CHECK,
        status=DiagnosticStatus.PASS if result.valid else DiagnosticStatus.FAIL,
        recommendation="Fix configuration errors" if not result.valid else None,
    )


def _check_config_permissions() -> DiagnosticCheck:
    from preonic.utils.paths import get_config_dir

    config_dir = get_config_dir()
    if not config_dir.exists():
        try:
            config_dir.mkdir(parents=True, exist_ok=True)
            return DiagnosticCheck(
                id="config_permissions",
                title="Config directory access",
                description=f"Created {config_dir}",
                severity=DiagnosticSeverity.CHECK,
                status=DiagnosticStatus.PASS,
            )
        except OSError as exc:
            return DiagnosticCheck(
                id="config_permissions",
                title="Config directory access",
                description=str(exc),
                severity=DiagnosticSeverity.FAILURE,
                status=DiagnosticStatus.FAIL,
                recommendation="Check filesystem permissions",
            )

    readable = os.access(config_dir, os.R_OK)
    writable = os.access(config_dir, os.W_OK)
    status = DiagnosticStatus.PASS if (readable and writable) else DiagnosticStatus.WARN
    detail = f"read={readable}, write={writable}"
    return DiagnosticCheck(
        id="config_permissions",
        title="Config directory access",
        description=detail,
        severity=DiagnosticSeverity.WARNING
        if status == DiagnosticStatus.WARN
        else DiagnosticSeverity.CHECK,
        status=status,
        recommendation="Check directory permissions" if not writable else None,
    )


def _check_cache_dir() -> DiagnosticCheck:
    from preonic.utils.paths import get_cache_dir

    cache_dir = get_cache_dir()
    try:
        cache_dir.mkdir(parents=True, exist_ok=True)
        return DiagnosticCheck(
            id="cache_dir",
            title="Cache directory",
            description=str(cache_dir),
            severity=DiagnosticSeverity.CHECK,
            status=DiagnosticStatus.PASS,
        )
    except OSError as exc:
        return DiagnosticCheck(
            id="cache_dir",
            title="Cache directory",
            description=str(exc),
            severity=DiagnosticSeverity.WARNING,
            status=DiagnosticStatus.WARN,
            recommendation="Cache operations may fail",
        )


def _check_terminal() -> DiagnosticCheck:
    tty = hasattr(sys.stdout, "isatty") and sys.stdout.isatty()
    return DiagnosticCheck(
        id="terminal",
        title="Interactive terminal",
        description="interactive" if tty else "non-interactive",
        severity=DiagnosticSeverity.INFO,
        status=DiagnosticStatus.PASS,
    )


def _check_stderr() -> DiagnosticCheck:
    ok = hasattr(sys.stderr, "write") and sys.stderr.writable()
    return DiagnosticCheck(
        id="stderr",
        title="Stderr available",
        description="writable" if ok else "not writable",
        severity=DiagnosticSeverity.CHECK,
        status=DiagnosticStatus.PASS if ok else DiagnosticStatus.WARN,
    )


def _check_unicode() -> DiagnosticCheck:
    encoding = getattr(sys.stdout, "encoding", "") or ""
    has_unicode = encoding.lower() in ("utf-8", "utf8")
    return DiagnosticCheck(
        id="unicode",
        title="Unicode support",
        description=f"stdout encoding: {encoding}",
        severity=DiagnosticSeverity.CHECK,
        status=DiagnosticStatus.PASS if has_unicode else DiagnosticStatus.WARN,
        recommendation="Set locale to UTF-8 for best experience" if not has_unicode else None,
    )


def _check_color() -> DiagnosticCheck:
    import os as _os

    tty = hasattr(sys.stdout, "isatty") and sys.stdout.isatty()
    if not tty:
        return DiagnosticCheck(
            id="color",
            title="Color support",
            description="non-interactive terminal",
            severity=DiagnosticSeverity.INFO,
            status=DiagnosticStatus.PASS,
        )
    term = _os.environ.get("TERM", "")
    colorterm = _os.environ.get("COLORTERM", "")
    has_color = colorterm.lower() in ("truecolor", "24bit") or "color" in term
    return DiagnosticCheck(
        id="color",
        title="Color support",
        description=f"TERM={term}, COLORTERM={colorterm}",
        severity=DiagnosticSeverity.INFO,
        status=DiagnosticStatus.PASS if has_color else DiagnosticStatus.WARN,
    )


def _check_internet() -> DiagnosticCheck:
    import socket

    try:
        socket.create_connection(("1.1.1.1", 53), timeout=3)
        return DiagnosticCheck(
            id="internet",
            title="Internet connectivity",
            description="reachable",
            severity=DiagnosticSeverity.INFO,
            status=DiagnosticStatus.PASS,
        )
    except (OSError, TimeoutError):
        return DiagnosticCheck(
            id="internet",
            title="Internet connectivity",
            description="unreachable",
            severity=DiagnosticSeverity.WARNING,
            status=DiagnosticStatus.WARN,
            recommendation="Some features may require internet access",
        )


def _check_disk_space() -> DiagnosticCheck:
    usage = shutil.disk_usage("/")
    free_gb = usage.free / (1024**3)
    status = DiagnosticStatus.PASS if free_gb > 1 else DiagnosticStatus.WARN
    return DiagnosticCheck(
        id="disk_space",
        title="Available disk space",
        description=f"{free_gb:.1f} GB free",
        severity=DiagnosticSeverity.CHECK,
        status=status,
        recommendation="Free up disk space" if status == DiagnosticStatus.WARN else None,
    )


def _check_temp_dir() -> DiagnosticCheck:
    import tempfile

    tmp = tempfile.gettempdir()
    return DiagnosticCheck(
        id="temp_dir",
        title="Temporary directory",
        description=tmp,
        severity=DiagnosticSeverity.CHECK,
        status=DiagnosticStatus.PASS,
    )


def _check_env_vars() -> DiagnosticCheck:
    important = ["HOME", "USER", "SHELL", "LANG", "PATH"]
    present = [v for v in important if os.environ.get(v)]
    missing = [v for v in important if not os.environ.get(v)]
    status = DiagnosticStatus.PASS if not missing else DiagnosticStatus.WARN
    return DiagnosticCheck(
        id="env_vars",
        title="Environment variables",
        description=f"present: {len(present)}, missing: {len(missing)}"
        + (f" ({', '.join(missing)})" if missing else ""),
        severity=DiagnosticSeverity.INFO,
        status=status,
    )


def _check_shell_completion() -> DiagnosticCheck:
    shell = os.environ.get("SHELL", "")
    return DiagnosticCheck(
        id="shell_completion",
        title="Shell completion",
        description=f"SHELL={shell or 'unknown'}",
        severity=DiagnosticSeverity.INFO,
        status=DiagnosticStatus.PASS,
    )


# ------------------------------------------------------------------
# Command
# ------------------------------------------------------------------


@app.callback(invoke_without_command=True)
def doctor(
    ctx: typer.Context,
    verbose: Annotated[bool, typer.Option("--verbose", "-V", help="Show extra detail.")] = False,
) -> None:
    """Run comprehensive system health checks."""
    obj = get_context(ctx)

    from preonic.services.diagnostics import DiagnosticService

    svc = DiagnosticService(title="System Diagnostics")
    checks = [
        _check_python_version,
        _check_required_deps,
        _check_config_validity,
        _check_config_permissions,
        _check_cache_dir,
        _check_terminal,
        _check_stderr,
        _check_unicode,
        _check_color,
        _check_internet,
        _check_disk_space,
        _check_temp_dir,
        _check_env_vars,
        _check_shell_completion,
    ]
    for fn in checks:
        svc.register(fn)

    result = svc.run()

    if obj.json_mode:
        output = {
            "title": result.title,
            "summary": result.summary_line,
            "pass_count": result.pass_count,
            "warn_count": result.warn_count,
            "fail_count": result.fail_count,
            "checks": [c.model_dump() for c in result.checks],
        }
        console.print(json.dumps(output, indent=2, default=str))
    else:
        from rich.table import Table
        from rich.text import Text

        table = Table(show_header=True, header_style="bold")
        table.add_column("Check")
        table.add_column("Status", justify="center")
        if verbose:
            table.add_column("Detail")

        for check in result.checks:
            if check.status == DiagnosticStatus.PASS:
                icon = Text("OK", style="bold green")
            elif check.status == DiagnosticStatus.FAIL:
                icon = Text("FAIL", style="bold red")
            elif check.status == DiagnosticStatus.WARN:
                icon = Text("WARN", style="bold yellow")
            else:
                icon = Text("SKIP", style="blue")

            row: list[str | Text] = [check.title, icon]
            if verbose:
                row.append(check.detail or check.description)
            table.add_row(*row)

        console.print(table)
        console.print()

        if not result.has_failures:
            console.print("[bold green]All checks passed.[/]")
            if result.warn_count:
                console.print(f"[bold yellow]{result.summary_line}[/]")
        else:
            console.print(f"[bold]{result.summary_line}[/]")
            if result.has_failures:
                console.print("[bold red]Some checks failed. Review the output above.[/]")
                raise typer.Exit(code=1)
