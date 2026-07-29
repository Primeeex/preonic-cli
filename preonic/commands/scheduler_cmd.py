"""Scheduler commands — list, add, remove, run, and inspect scheduled jobs."""

from __future__ import annotations

import json
from typing import Annotated

import typer

from preonic.core.context import get_context
from preonic.formatters.output import console, print_error, print_info, print_success

app = typer.Typer(
    name="scheduler",
    help="Manage scheduled jobs with cron and one-time execution.",
    callback=lambda: None,
)


@app.callback(invoke_without_command=True)
def _main(ctx: typer.Context) -> None:
    if ctx.invoked_subcommand is not None:
        return
    console.print("Use [cyan]'preonic scheduler --help'[/] for available commands.")


@app.command("list")
def list_jobs(
    ctx: typer.Context,
) -> None:
    """Show all scheduled jobs."""
    from preonic.services.scheduler_service import SchedulerService

    obj = get_context(ctx)
    svc = SchedulerService()
    jobs = svc.list_jobs()

    if obj.json_mode:
        typer.echo(json.dumps(jobs, indent=2, default=str))
        return

    if not jobs:
        print_info("No scheduled jobs.")
        return

    from rich.table import Table

    table = Table(title="Scheduled Jobs")
    table.add_column("ID", style="bold")
    table.add_column("Name")
    table.add_column("Command")
    table.add_column("Schedule")
    table.add_column("Enabled")
    table.add_column("Next Run")
    table.add_column("Last Run")

    for job in jobs:
        enabled = "[green]yes[/]" if job.get("enabled") else "[red]no[/]"
        schedule = job.get("cron_expr", "")
        table.add_row(
            job.get("id", ""),
            job.get("name", ""),
            job.get("command", ""),
            schedule,
            enabled,
            job.get("next_run", "") or "N/A",
            job.get("last_run", "") or "N/A",
        )

    console.print(table)
    print_info(f"Total: {len(jobs)} {jobs and 'job' if len(jobs) == 1 else 'jobs'}")


@app.command()
def add(
    ctx: typer.Context,
    command: Annotated[str, typer.Argument(help="Shell command to execute.")],
    name: Annotated[str, typer.Option("--name", "-n", help="Human-readable name.")] = "",
    cron: Annotated[
        str | None, typer.Option("--cron", "-c", help="Cron expression (5 fields).")
    ] = None,
    once: Annotated[bool, typer.Option("--once", help="Run once at the next opportunity.")] = False,
) -> None:
    """Add a new scheduled job."""
    from preonic.services.scheduler_service import SchedulerService

    obj = get_context(ctx)

    if not cron and not once:
        print_error("Provide --cron or --once to specify a schedule.")
        raise typer.Exit(code=1)

    try:
        svc = SchedulerService()
        job = svc.add_job(command, cron, name=name, once=once)
    except Exception as exc:
        print_error(str(exc))
        raise typer.Exit(code=1) from exc

    if obj.json_mode:
        typer.echo(json.dumps(job, indent=2, default=str))
        return

    print_success(f"Job added: [bold]{job['id']}[/] ({job['name']})")


@app.command()
def remove(
    ctx: typer.Context,
    job_id: Annotated[str, typer.Argument(help="ID of the job to remove.")],
) -> None:
    """Remove a scheduled job."""
    from preonic.services.scheduler_service import SchedulerService

    obj = get_context(ctx)
    svc = SchedulerService()

    try:
        removed = svc.remove_job(job_id)
    except Exception as exc:
        print_error(str(exc))
        raise typer.Exit(code=1) from exc

    if not removed:
        print_error(f"Job not found: {job_id}")
        raise typer.Exit(code=1)

    if obj.json_mode:
        typer.echo(json.dumps({"removed": True, "id": job_id}, indent=2))
        return

    print_success(f"Job removed: [bold]{job_id}[/]")


@app.command()
def run(
    ctx: typer.Context,
    job_id: Annotated[str, typer.Argument(help="ID of the job to run.")],
) -> None:
    """Manually trigger a job."""
    from preonic.services.scheduler_service import SchedulerService

    obj = get_context(ctx)
    svc = SchedulerService()

    try:
        job = svc.run_job(job_id)
    except Exception as exc:
        print_error(str(exc))
        raise typer.Exit(code=1) from exc

    if obj.json_mode:
        typer.echo(json.dumps(job, indent=2, default=str))
        return

    history = job.get("history", [])
    last = history[-1] if history else {}
    status = last.get("status", "unknown")

    if status == "success":
        print_success(f"Job [bold]{job_id}[/] executed successfully.")
    else:
        print_error(f"Job [bold]{job_id}[/] failed.")

    output = last.get("output", "").strip()
    if output:
        console.print(f"[dim]{output}[/]")


@app.command()
def history(
    ctx: typer.Context,
    job: Annotated[str | None, typer.Option("--job", "-j", help="Filter by job ID.")] = None,
) -> None:
    """Show execution history for jobs."""
    from preonic.services.scheduler_service import SchedulerService

    obj = get_context(ctx)
    svc = SchedulerService()

    try:
        entries = svc.get_history(job)
    except Exception as exc:
        print_error(str(exc))
        raise typer.Exit(code=1) from exc

    if obj.json_mode:
        typer.echo(json.dumps(entries, indent=2, default=str))
        return

    if not entries:
        print_info("No execution history.")
        return

    from rich.table import Table

    table = Table(title="Execution History")
    table.add_column("Job ID", style="bold")
    table.add_column("Status")
    table.add_column("Timestamp")
    table.add_column("Output")

    for entry in entries:
        status = entry.get("status", "")
        style = "green" if status == "success" else "red"
        output = entry.get("output", "").strip()
        if len(output) > 120:
            output = output[:117] + "..."
        table.add_row(
            entry.get("job_id", ""),
            f"[{style}]{status}[/]",
            entry.get("timestamp", ""),
            output,
        )

    console.print(table)
    print_info(f"Total: {len(entries)} entries")
