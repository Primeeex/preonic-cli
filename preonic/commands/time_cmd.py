"""Time commands — current time, timestamps, timezone conversion, countdown."""

from __future__ import annotations

import json
import time
from datetime import datetime, timezone
from typing import Annotated

import typer

from preonic.core.context import get_context
from preonic.formatters.output import console, print_error, print_info

app = typer.Typer(
    name="time",
    help="Time utilities: current time, timestamps, timezones, and countdowns.",
    no_args_is_help=True,
    callback=lambda: None,
)


@app.callback(invoke_without_command=True)
def _main(ctx: typer.Context) -> None:
    if ctx.invoked_subcommand is not None:
        return
    console.print("Use [cyan]'preonic time --help'[/] for available commands.")


@app.command()
def now(
    ctx: typer.Context,
    json_output: Annotated[bool, typer.Option("--json", help="Output as JSON.")] = False,
    utc: Annotated[bool, typer.Option("--utc", help="Show UTC time.")] = False,
    fmt: Annotated[
        str | None, typer.Option("--format", "-f", help="strftime format string.")
    ] = None,
) -> None:
    """Display the current date and time."""
    obj = get_context(ctx)
    tz = timezone.utc if utc else None  # noqa: UP017
    dt = datetime.now(tz)

    data = {
        "datetime": dt.isoformat(),
        "date": dt.strftime("%Y-%m-%d"),
        "time": dt.strftime("%H:%M:%S"),
        "timestamp": int(dt.timestamp()),
        "utc": utc,
    }

    if obj.json_mode or json_output:
        console.print(json.dumps(data, indent=2))
        return

    from rich.table import Table

    table = Table(show_header=False, box=None, padding=(0, 2))
    table.add_column("Property", style="bold cyan")
    table.add_column("Value")

    if fmt:
        table.add_row("Formatted", dt.strftime(fmt))
    else:
        table.add_row("Date", dt.strftime("%Y-%m-%d"))
        table.add_row("Time", dt.strftime("%H:%M:%S"))

    table.add_row("Day of Week", dt.strftime("%A"))
    table.add_row("Timestamp", str(int(dt.timestamp())))
    table.add_row("Timezone", "UTC" if utc else dt.astimezone().tzname())

    console.print(table)


@app.command()
def unix(
    ctx: typer.Context,
    value: Annotated[
        str | None, typer.Argument(help="Timestamp to convert (default: now).")
    ] = None,
) -> None:
    """Convert between Unix timestamp and datetime."""
    obj = get_context(ctx)

    if value is not None:
        try:
            ts = float(value)
        except ValueError:
            print_error(f"Invalid timestamp: {value}")
            raise typer.Exit(code=1) from None
    else:
        ts = time.time()

    dt = datetime.fromtimestamp(ts, tz=timezone.utc)  # noqa: UP017

    data = {
        "timestamp": ts,
        "datetime_utc": dt.isoformat(),
        "datetime_local": datetime.fromtimestamp(ts).isoformat(),
    }

    if obj.json_mode:
        console.print(json.dumps(data, indent=2))
        return

    from rich.table import Table

    table = Table(show_header=False, box=None, padding=(0, 2))
    table.add_column("Property", style="bold cyan")
    table.add_column("Value")

    table.add_row("Timestamp", str(ts))
    table.add_row("UTC", dt.strftime("%Y-%m-%d %H:%M:%S UTC"))
    table.add_row("Local", datetime.fromtimestamp(ts).strftime("%Y-%m-%d %H:%M:%S"))

    console.print(table)


@app.command()
def convert(
    ctx: typer.Context,
    source_tz: Annotated[str, typer.Argument(help="Source timezone (e.g. US/Eastern).")],
    target_tz: Annotated[str, typer.Argument(help="Target timezone (e.g. Europe/London).")],
    time_str: Annotated[
        str | None, typer.Option("--time", "-t", help="Time string (HH:MM or HH:MM:SS).")
    ] = None,
) -> None:
    """Convert a time between two timezones."""
    obj = get_context(ctx)

    try:
        from zoneinfo import ZoneInfo

        src = ZoneInfo(source_tz)
        tgt = ZoneInfo(target_tz)
    except Exception as exc:
        print_error(f"Invalid timezone: {exc}")
        raise typer.Exit(code=1) from exc

    now = datetime.now()
    if time_str:
        parts = time_str.split(":")
        dt_time = now.replace(
            hour=int(parts[0]), minute=int(parts[1]), second=int(parts[2]) if len(parts) > 2 else 0
        )
    else:
        dt_time = now

    src_dt = dt_time.replace(tzinfo=src)
    tgt_dt = src_dt.astimezone(tgt)

    data = {
        "source_timezone": source_tz,
        "target_timezone": target_tz,
        "source_time": src_dt.strftime("%Y-%m-%d %H:%M:%S %Z"),
        "target_time": tgt_dt.strftime("%Y-%m-%d %H:%M:%S %Z"),
    }

    if obj.json_mode:
        console.print(json.dumps(data, indent=2))
        return

    from rich.table import Table

    table = Table(show_header=False, box=None, padding=(0, 2))
    table.add_column("Timezone", style="bold cyan")
    table.add_column("Time")

    table.add_row(source_tz, src_dt.strftime("%Y-%m-%d %H:%M:%S %Z"))
    table.add_row(target_tz, tgt_dt.strftime("%Y-%m-%d %H:%M:%S %Z"))

    console.print(table)


@app.command(name="timezone")
def tz_list(
    ctx: typer.Context,
    search: Annotated[
        str | None, typer.Option("--search", "-s", help="Search timezone names.")
    ] = None,
) -> None:
    """List available timezones."""
    obj = get_context(ctx)

    try:
        from zoneinfo import available_timezones

        all_tz = sorted(available_timezones())
    except Exception:
        all_tz = []

    if search:
        all_tz = [tz for tz in all_tz if search.lower() in tz.lower()]

    data = {"timezones": all_tz, "count": len(all_tz), "search": search}

    if obj.json_mode:
        console.print(json.dumps(data, indent=2))
        return

    if not all_tz:
        print_info("No timezones found matching your search.")
        return

    from rich.table import Table

    table = Table(box=None, padding=(0, 2))
    table.add_column("#", justify="right", style="dim")
    table.add_column("Timezone", style="bold cyan")

    for i, tz in enumerate(all_tz, 1):
        table.add_row(str(i), tz)

    console.print(table)
    print_info(f"Total: {len(all_tz)} timezone(s)")


@app.command()
def countdown(
    ctx: typer.Context,
    seconds: Annotated[int, typer.Argument(help="Seconds to count down from.")],
) -> None:
    """Display a countdown timer in the terminal."""
    obj = get_context(ctx)

    if obj.json_mode:
        console.print(json.dumps({"countdown_seconds": seconds}, indent=2))
        return

    if seconds <= 0:
        print_error("Countdown duration must be positive.")
        raise typer.Exit(code=1)

    try:
        from rich.live import Live
        from rich.text import Text

        with Live(refresh_per_second=1, screen=False) as live:
            for remaining in range(seconds, 0, -1):
                mins, secs = divmod(remaining, 60)
                hours, mins = divmod(mins, 60)
                text = Text(
                    f"  Countdown: {hours:02d}:{mins:02d}:{secs:02d} remaining",
                    style="bold cyan",
                )
                live.update(text)
                time.sleep(1)
        print_info("Time's up!")
    except KeyboardInterrupt:
        console.print("\n[yellow]Countdown cancelled.[/]")
