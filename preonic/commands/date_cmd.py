"""Date utilities commands."""

from __future__ import annotations

import json as json_mod
from typing import Annotated

import typer

from preonic.core.context import get_context
from preonic.formatters.output import console, print_error, print_success

app = typer.Typer(
    invoke_without_command=True,
    help="Date utilities: calendar, calculations, and conversions.",
)


@app.callback(invoke_without_command=True)
def _main(ctx: typer.Context) -> None:
    if ctx.invoked_subcommand is not None:
        return
    console.print("Use [cyan]'preonic date --help'[/] for available commands.")


@app.command()
def today(
    ctx: typer.Context,
    json_output: Annotated[bool, typer.Option("--json", help="Output as JSON.")] = False,
) -> None:
    """Show today's date info."""
    from preonic.services.date_service import DateService

    obj = get_context(ctx)

    try:
        data = DateService.today()
    except Exception as exc:
        print_error(f"Failed to get today's date: {exc}")
        raise typer.Exit(code=1) from exc

    if obj.json_mode or json_output:
        console.print(json_mod.dumps(data, indent=2))
        return

    from rich.table import Table

    table = Table(show_header=False, box=None, padding=(0, 2))
    table.add_column("Property", style="bold cyan")
    table.add_column("Value")
    table.add_row("Date", data["date"])
    table.add_row("Day of Week", data["day_of_week"])
    table.add_row("Day of Year", str(data["day_of_year"]))
    table.add_row("ISO Format", data["iso_format"])
    table.add_row("Unix Timestamp", str(data["unix_timestamp"]))
    table.add_row("Week Number", str(data["week_number"]))

    console.print(table)
    print_success(f"Today is {data['day_of_week']}, {data['date']}")


@app.command()
def tomorrow(
    ctx: typer.Context,
    json_output: Annotated[bool, typer.Option("--json", help="Output as JSON.")] = False,
) -> None:
    """Show tomorrow's date info."""
    from preonic.services.date_service import DateService

    obj = get_context(ctx)

    try:
        data = DateService.tomorrow()
    except Exception as exc:
        print_error(f"Failed to get tomorrow's date: {exc}")
        raise typer.Exit(code=1) from exc

    if obj.json_mode or json_output:
        console.print(json_mod.dumps(data, indent=2))
        return

    from rich.table import Table

    table = Table(show_header=False, box=None, padding=(0, 2))
    table.add_column("Property", style="bold cyan")
    table.add_column("Value")
    table.add_row("Date", data["date"])
    table.add_row("Day of Week", data["day_of_week"])
    table.add_row("Day of Year", str(data["day_of_year"]))
    table.add_row("ISO Format", data["iso_format"])
    table.add_row("Unix Timestamp", str(data["unix_timestamp"]))
    table.add_row("Week Number", str(data["week_number"]))

    console.print(table)
    print_success(f"Tomorrow is {data['day_of_week']}, {data['date']}")


@app.command()
def yesterday(
    ctx: typer.Context,
    json_output: Annotated[bool, typer.Option("--json", help="Output as JSON.")] = False,
) -> None:
    """Show yesterday's date info."""
    from preonic.services.date_service import DateService

    obj = get_context(ctx)

    try:
        data = DateService.yesterday()
    except Exception as exc:
        print_error(f"Failed to get yesterday's date: {exc}")
        raise typer.Exit(code=1) from exc

    if obj.json_mode or json_output:
        console.print(json_mod.dumps(data, indent=2))
        return

    from rich.table import Table

    table = Table(show_header=False, box=None, padding=(0, 2))
    table.add_column("Property", style="bold cyan")
    table.add_column("Value")
    table.add_row("Date", data["date"])
    table.add_row("Day of Week", data["day_of_week"])
    table.add_row("Day of Year", str(data["day_of_year"]))
    table.add_row("ISO Format", data["iso_format"])
    table.add_row("Unix Timestamp", str(data["unix_timestamp"]))
    table.add_row("Week Number", str(data["week_number"]))

    console.print(table)
    print_success(f"Yesterday was {data['day_of_week']}, {data['date']}")


@app.command()
def calendar(
    ctx: typer.Context,
    json_output: Annotated[bool, typer.Option("--json", help="Output as JSON.")] = False,
    month: Annotated[int | None, typer.Option("--month", "-m", help="Month (1-12).")] = None,
    year: Annotated[int | None, typer.Option("--year", "-y", help="Year (e.g. 2025).")] = None,
) -> None:
    """Show a calendar for the given month and year."""
    from preonic.services.date_service import DateService

    obj = get_context(ctx)

    try:
        data = DateService.calendar(month=month, year=year)
    except Exception as exc:
        print_error(f"Failed to generate calendar: {exc}")
        raise typer.Exit(code=1) from exc

    if obj.json_mode or json_output:
        console.print(json_mod.dumps(data, indent=2))
        return

    console.print(
        f"[bold cyan]{data['month_name']} {data['year']}[/] ({data['days_in_month']} days)"
    )
    console.print(data["calendar_text"])


@app.command()
def weekday(
    ctx: typer.Context,
    json_output: Annotated[bool, typer.Option("--json", help="Output as JSON.")] = False,
    date_str: Annotated[
        str | None, typer.Option("--date", "-d", help="Date in YYYY-MM-DD format (default: today).")
    ] = None,
) -> None:
    """Show the day of the week for a given date."""
    from preonic.services.date_service import DateService

    obj = get_context(ctx)

    try:
        data = DateService.weekday(date_str=date_str)
    except Exception as exc:
        print_error(f"Failed to determine weekday: {exc}")
        raise typer.Exit(code=1) from exc

    if obj.json_mode or json_output:
        console.print(json_mod.dumps(data, indent=2))
        return

    from rich.table import Table

    table = Table(show_header=False, box=None, padding=(0, 2))
    table.add_column("Property", style="bold cyan")
    table.add_column("Value")
    table.add_row("Date", data["date"])
    table.add_row("Day of Week", data["day_of_week"])
    table.add_row("Day of Year", str(data["day_of_year"]))
    table.add_row("Week Number", str(data["week_number"]))
    table.add_row("Weekend", "Yes" if data["is_weekend"] else "No")

    console.print(table)
    print_success(f"{data['date']} is a {data['day_of_week']}")


@app.command()
def add(
    ctx: typer.Context,
    date_arg: Annotated[str, typer.Argument(help="Date in YYYY-MM-DD format.")],
    json_output: Annotated[bool, typer.Option("--json", help="Output as JSON.")] = False,
    days: Annotated[int, typer.Option("--days", help="Days to add.")] = 0,
    months: Annotated[int, typer.Option("--months", help="Months to add.")] = 0,
    years: Annotated[int, typer.Option("--years", help="Years to add.")] = 0,
) -> None:
    """Add time to a date."""
    from preonic.services.date_service import DateService

    obj = get_context(ctx)

    try:
        data = DateService.add(date_arg, days=days, months=months, years=years)
    except Exception as exc:
        print_error(f"Failed to add to date: {exc}")
        raise typer.Exit(code=1) from exc

    if obj.json_mode or json_output:
        console.print(json_mod.dumps(data, indent=2))
        return

    from rich.table import Table

    table = Table(show_header=False, box=None, padding=(0, 2))
    table.add_column("Property", style="bold cyan")
    table.add_column("Value")
    table.add_row("Original", data["original"])
    table.add_row("Added", f"{days}d, {months}m, {years}y")
    table.add_row("Result", data["date"])
    table.add_row("Day of Week", data["day_of_week"])

    console.print(table)
    print_success(f"{data['original']} + {days}d/{months}m/{years}y = {data['date']}")


@app.command()
def subtract(
    ctx: typer.Context,
    date_arg: Annotated[str, typer.Argument(help="Date in YYYY-MM-DD format.")],
    json_output: Annotated[bool, typer.Option("--json", help="Output as JSON.")] = False,
    days: Annotated[int, typer.Option("--days", help="Days to subtract.")] = 0,
    months: Annotated[int, typer.Option("--months", help="Months to subtract.")] = 0,
    years: Annotated[int, typer.Option("--years", help="Years to subtract.")] = 0,
) -> None:
    """Subtract time from a date."""
    from preonic.services.date_service import DateService

    obj = get_context(ctx)

    try:
        data = DateService.subtract(date_arg, days=days, months=months, years=years)
    except Exception as exc:
        print_error(f"Failed to subtract from date: {exc}")
        raise typer.Exit(code=1) from exc

    if obj.json_mode or json_output:
        console.print(json_mod.dumps(data, indent=2))
        return

    from rich.table import Table

    table = Table(show_header=False, box=None, padding=(0, 2))
    table.add_column("Property", style="bold cyan")
    table.add_column("Value")
    table.add_row("Original", data["original"])
    table.add_row("Subtracted", f"{days}d, {months}m, {years}y")
    table.add_row("Result", data["date"])
    table.add_row("Day of Week", data["day_of_week"])

    console.print(table)
    print_success(f"{data['original']} - {days}d/{months}m/{years}y = {data['date']}")


@app.command()
def diff(
    ctx: typer.Context,
    date_a: Annotated[str, typer.Argument(help="First date (YYYY-MM-DD).")],
    date_b: Annotated[str, typer.Argument(help="Second date (YYYY-MM-DD).")],
    json_output: Annotated[bool, typer.Option("--json", help="Output as JSON.")] = False,
) -> None:
    """Calculate the difference between two dates."""
    from preonic.services.date_service import DateService

    obj = get_context(ctx)

    try:
        data = DateService.diff(date_a, date_b)
    except Exception as exc:
        print_error(f"Failed to calculate diff: {exc}")
        raise typer.Exit(code=1) from exc

    if obj.json_mode or json_output:
        console.print(json_mod.dumps(data, indent=2))
        return

    from rich.table import Table

    table = Table(show_header=False, box=None, padding=(0, 2))
    table.add_column("Property", style="bold cyan")
    table.add_column("Value")
    table.add_row("Date A", data["date_a"])
    table.add_row("Date B", data["date_b"])
    table.add_row("Days", str(data["days"]))
    table.add_row("Weeks", str(data["weeks"]))
    table.add_row("Months", str(data["months"]))
    table.add_row("Years", str(data["years"]))

    console.print(table)
    print_success(
        f"{data['date_a']} -> {data['date_b']}: "
        f"{data['days']}d / {data['weeks']}w / {data['months']}m / {data['years']}y"
    )
