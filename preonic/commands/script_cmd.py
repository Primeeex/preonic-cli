"""Script runner for Preonic automation."""

from __future__ import annotations

import json as json_mod
import re
import subprocess
import sys
import time
from pathlib import Path
from typing import Annotated, Any

import typer

from preonic.core.context import get_context
from preonic.formatters.output import console, print_error, print_success

app = typer.Typer(
    invoke_without_command=True,
    help="Run Preonic script files with command chaining.",
)

SCRIPT_TEMPLATE = """\
#!/usr/bin/env preonic script
#
# Preonic script file
# Each line is a 'preonic <command> <args>' invocation.
# Lines starting with # are comments.
# Use VAR=value to set variables (available as $VAR in subsequent commands).
# Use 'set -e' to stop on first error.
#

set -e

# Example variable assignment
# ENV=production

# Example commands
# preonic info --json
# preonic date now --format "$ENV"
"""


def _substitute_vars(line: str, variables: dict[str, str]) -> str:
    """Replace $VAR references with their values."""

    def _replace(match: re.Match[str]) -> str:
        var_name = match.group(1)
        return variables.get(var_name, match.group(0))

    return re.sub(r"\$([A-Za-z_][A-Za-z0-9_]*)", _replace, line)


def _parse_line(line: str) -> tuple[str, str | None]:
    """Parse a script line into (type, value).

    Returns one of:
        ("comment", None)
        ("set_e", None)
        ("var", (name, value))
        ("command", raw_line)
    """
    stripped = line.strip()
    if not stripped or stripped.startswith("#"):
        return ("comment", None)
    if stripped == "set -e":
        return ("set_e", None)
    if "=" in stripped and not stripped.startswith("preonic"):
        name, _, value = stripped.partition("=")
        name = name.strip()
        if name.isidentifier():
            return ("var", f"{name}={value.strip()}")
    return ("command", stripped)


def _run_command(
    raw_line: str,
    variables: dict[str, str],
) -> dict[str, Any]:
    """Execute a single preonic command and return its result dict."""
    substituted = _substitute_vars(raw_line, variables)
    parts = substituted.split()
    cmd = [sys.executable, "-m", "preonic", *parts]

    start = time.monotonic()
    result = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
    )
    elapsed_ms = round((time.monotonic() - start) * 1000, 1)

    return {
        "command": substituted,
        "exit_code": result.returncode,
        "stdout": result.stdout,
        "stderr": result.stderr,
        "elapsed_ms": elapsed_ms,
    }


@app.command()
def run(
    ctx: typer.Context,
    script_file: Annotated[str, typer.Argument(help="Path to the script file.")],
    json_output: Annotated[
        bool, typer.Option("--json", "-j", help="Output results as JSON.")
    ] = False,
) -> None:
    """Execute a Preonic script file (one command per line)."""
    obj = get_context(ctx)
    use_json = json_output or obj.json_mode

    path = Path(script_file)
    if not path.is_file():
        print_error(f"Script file not found: {script_file}")
        raise typer.Exit(code=1)

    lines = path.read_text(encoding="utf-8").splitlines()
    variables: dict[str, str] = {}
    stop_on_error = False
    results: list[dict[str, Any]] = []
    total_start = time.monotonic()

    for line_num, raw_line in enumerate(lines, start=1):
        kind, value = _parse_line(raw_line)

        if kind == "comment":
            continue
        if kind == "set_e":
            stop_on_error = True
            continue
        if kind == "var" and value is not None:
            name, _, val = value.partition("=")
            variables[name] = val
            continue

        result = _run_command(raw_line, variables)
        result["line"] = line_num
        results.append(result)

        if result["exit_code"] != 0:
            status = f"[bold red]FAIL[/] (exit {result['exit_code']})"
        else:
            status = "[bold green]OK[/]"

        if not use_json:
            console.print(f"  L{line_num:4d}  {status}  {result['command']}")
            if result["stdout"]:
                for out_line in result["stdout"].splitlines():
                    console.print(f"         {out_line}")
            if result["stderr"]:
                for err_line in result["stderr"].splitlines():
                    console.print(f"         [dim]{err_line}[/]")

        if stop_on_error and result["exit_code"] != 0:
            if not use_json:
                print_error(f"Stopping at line {line_num} (set -e)")
            break

    total_elapsed = round((time.monotonic() - total_start) * 1000, 1)
    passed = sum(1 for r in results if r["exit_code"] == 0)
    failed = sum(1 for r in results if r["exit_code"] != 0)

    if use_json:
        output: dict[str, Any] = {
            "commands": results,
            "total": len(results),
            "passed": passed,
            "failed": failed,
            "elapsed_ms": total_elapsed,
        }
        typer.echo(json_mod.dumps(output, indent=2, default=str))
    else:
        console.print()
        summary = f"{passed} passed, {failed} failed, {len(results)} total"
        if failed:
            print_error(f"{summary} ({total_elapsed}ms)")
        else:
            print_success(f"{summary} ({total_elapsed}ms)")

    if failed:
        raise typer.Exit(code=1)


@app.command()
def create(
    ctx: typer.Context,
    script_file: Annotated[str, typer.Argument(help="Path for the new script file.")],
    overwrite: Annotated[
        bool, typer.Option("--overwrite", help="Overwrite existing file.")
    ] = False,
) -> None:
    """Create a new Preonic script file from a template."""
    obj = get_context(ctx)

    path = Path(script_file)
    if path.exists() and not overwrite:
        print_error(f"File already exists: {script_file}. Use --overwrite.")
        raise typer.Exit(code=1)

    path.write_text(SCRIPT_TEMPLATE, encoding="utf-8")
    path.chmod(0o755)

    if obj.json_mode:
        typer.echo(json_mod.dumps({"created": str(path.resolve())}, indent=2))
    else:
        print_success(f"Created script: {path}")
        console.print("  Edit the file, then run with [cyan]'preonic script run <file>'[/]")
