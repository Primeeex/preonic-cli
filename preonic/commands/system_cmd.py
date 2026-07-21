"""System commands — info, monitor, resources, hardware, processes, environment, uptime."""

from __future__ import annotations

import json
import os
from typing import Annotated

import typer

from preonic.core.context import get_context
from preonic.exceptions import CommandError
from preonic.formatters.output import console, print_error, print_info

app = typer.Typer(
    invoke_without_command=True,
    help="System information, monitoring, and hardware detection.",
)


@app.callback(invoke_without_command=True)
def _main(ctx: typer.Context) -> None:
    if ctx.invoked_subcommand is not None:
        return
    console.print("Use [cyan]'preonic system --help'[/] for available commands.")


@app.command()
def info(
    ctx: typer.Context,
    verbose: Annotated[
        bool, typer.Option("--verbose", "-v", help="Show detailed information.")
    ] = False,
) -> None:
    """Display comprehensive system information."""
    from preonic.services.system_service import SystemService

    obj = get_context(ctx)
    data = SystemService.info()

    if obj.json_mode:
        console.print(json.dumps(data, indent=2, default=str))
        return

    from rich.table import Table

    table = Table(show_header=False, box=None, padding=(0, 2))
    table.add_column("Property", style="bold cyan")
    table.add_column("Value")

    table.add_row("OS", f"{data['os']['system']} {data['os']['release']}")
    table.add_row("Kernel", data.get("kernel", ""))
    table.add_row("Architecture", data["os"]["architecture"])
    table.add_row("Hostname", data["hostname"])

    uptime = data.get("uptime_seconds", 0)
    if uptime:
        days, rem = divmod(uptime, 86400)
        hours, rem = divmod(rem, 3600)
        minutes, _ = divmod(rem, 60)
        table.add_row("Uptime", f"{days}d {hours}h {minutes}m")

    cpu = data.get("cpu", {})
    if cpu:
        table.add_row("CPU Model", cpu.get("model", "Unknown"))
        table.add_row(
            "CPU Cores",
            f"{cpu.get('physical_cores', 0)} physical / {cpu.get('logical_cores', 0)} logical",
        )
        if verbose:
            table.add_row("CPU Usage", f"{cpu.get('usage_percent', 0)}%")
            table.add_row("CPU Frequency", f"{cpu.get('frequency_mhz', 0)} MHz")

    mem = data.get("memory", {})
    if mem:
        total_gb = mem.get("total_bytes", 0) / 1073741824
        used_gb = mem.get("used_bytes", 0) / 1073741824
        table.add_row("Memory", f"{used_gb:.1f} / {total_gb:.1f} GB ({mem.get('percent', 0)}%)")

    swap = data.get("swap", {})
    if swap and swap.get("total_bytes", 0) > 0:
        swap_total = swap["total_bytes"] / 1073741824
        swap_used = swap["used_bytes"] / 1073741824
        table.add_row("Swap", f"{swap_used:.1f} / {swap_total:.1f} GB ({swap.get('percent', 0)}%)")

    for disk in data.get("disks", []):
        total_gb = disk["total_bytes"] / 1073741824
        used_gb = disk["used_bytes"] / 1073741824
        table.add_row(
            f"Disk ({disk['mountpoint']})",
            f"{used_gb:.1f} / {total_gb:.1f} GB ({disk['percent']}%)",
        )

    for iface in data.get("network_interfaces", []):
        table.add_row(f"Interface ({iface['name']})", iface["ip"])

    gpu = data.get("gpu")
    if gpu:
        for g in gpu:
            table.add_row("GPU", g.get("model", ""))

    battery = data.get("battery")
    if battery:
        status = "Charging" if battery.get("power_plugged") else "On battery"
        table.add_row("Battery", f"{battery['percent']}% ({status})")

    table.add_row("Python", f"{data['python']['version']} ({data['python']['implementation']})")

    console.print(table)


@app.command()
def resources(ctx: typer.Context) -> None:
    """Show current CPU, memory, disk, and network usage."""
    from preonic.services.system_service import SystemService

    obj = get_context(ctx)
    data = SystemService.resources()

    if obj.json_mode:
        console.print(json.dumps(data, indent=2, default=str))
        return

    from rich.table import Table

    table = Table(show_header=False, box=None, padding=(0, 2))
    table.add_column("Resource", style="bold cyan")
    table.add_column("Usage")

    table.add_row("CPU", f"{data['cpu_percent']}%")
    mem = data["memory"]
    mem_used_gb = (mem["total_bytes"] - mem["available_bytes"]) / 1073741824
    mem_total_gb = mem["total_bytes"] / 1073741824
    table.add_row("Memory", f"{mem_used_gb:.1f} / {mem_total_gb:.1f} GB ({mem['percent']}%)")

    disk = data["disk"]
    disk_used_gb = disk["used_bytes"] / 1073741824
    disk_total_gb = disk["total_bytes"] / 1073741824
    table.add_row("Disk", f"{disk_used_gb:.1f} / {disk_total_gb:.1f} GB ({disk['percent']}%)")

    net = data["network"]
    table.add_row("Network Sent", f"{net['bytes_sent'] / 1048576:.1f} MB")
    table.add_row("Network Recv", f"{net['bytes_recv'] / 1048576:.1f} MB")

    table.add_row(
        "Load Average", f"{data['load_avg'][0]}, {data['load_avg'][1]}, {data['load_avg'][2]}"
    )

    console.print(table)


@app.command()
def monitor(ctx: typer.Context) -> None:
    """Display live system monitoring (CPU, RAM, disk, network)."""
    import time

    from preonic.services.system_service import SystemService

    obj = get_context(ctx)

    if obj.json_mode:
        snap = SystemService.monitor_snapshot()
        console.print(json.dumps(snap, indent=2, default=str))
        return

    from rich.live import Live
    from rich.table import Table
    from rich.text import Text

    refresh = 2

    def generate_table() -> Table:
        snap = SystemService.monitor_snapshot()
        table = Table(show_header=False, box=None, padding=(0, 2))
        table.add_column("Metric", style="bold cyan")
        table.add_column("Value")

        cpu_val = snap["cpu_percent"]
        cpu_style = "green" if cpu_val < 50 else ("yellow" if cpu_val < 80 else "red")
        table.add_row("CPU", Text(f"{cpu_val}%", style=cpu_style))

        mem_val = snap["memory_percent"]
        mem_style = "green" if mem_val < 50 else ("yellow" if mem_val < 80 else "red")
        table.add_row("Memory", Text(f"{mem_val}%", style=mem_style))

        disk_val = snap["disk_percent"]
        disk_style = "green" if disk_val < 50 else ("yellow" if disk_val < 80 else "red")
        table.add_row("Disk", Text(f"{disk_val}%", style=disk_style))

        table.add_row(
            "Load", f"{snap['load_avg'][0]}, {snap['load_avg'][1]}, {snap['load_avg'][2]}"
        )
        table.add_row("Processes", str(snap["process_count"]))

        uptime = snap["uptime_seconds"]
        days, rem = divmod(uptime, 86400)
        hours, rem = divmod(rem, 3600)
        minutes, _ = divmod(rem, 60)
        table.add_row("Uptime", f"{days}d {hours}h {minutes}m")

        table.add_row("Network Sent", f"{snap['network_sent_mb']} MB")
        table.add_row("Network Recv", f"{snap['network_recv_mb']} MB")

        return table

    with Live(generate_table(), refresh_per_second=1 / refresh, screen=True):
        try:
            while True:
                time.sleep(refresh)
        except KeyboardInterrupt:
            pass


@app.command()
def hardware(ctx: typer.Context) -> None:
    """Detect and display hardware information."""
    from preonic.services.hardware_service import HardwareService

    obj = get_context(ctx)
    data = HardwareService.info()

    if obj.json_mode:
        console.print(json.dumps(data, indent=2, default=str))
        return

    from rich.table import Table

    table = Table(show_header=False, box=None, padding=(0, 2))
    table.add_column("Component", style="bold cyan")
    table.add_column("Details")

    cpu = data.get("cpu", {})
    if cpu:
        table.add_row(
            "CPU Cores", f"{cpu['physical_cores']} physical / {cpu['logical_cores']} logical"
        )
        table.add_row(
            "CPU Frequency",
            f"Max: {cpu['max_frequency_mhz']} MHz, Current: {cpu['current_frequency_mhz']} MHz",
        )

    ram = data.get("ram", {})
    if ram:
        table.add_row("RAM", f"{ram['total_bytes'] / 1073741824:.1f} GB")

    swap = data.get("swap", {})
    if swap and swap.get("total_bytes", 0) > 0:
        table.add_row("Swap", f"{swap['total_bytes'] / 1073741824:.1f} GB")

    for disk in data.get("storage", []):
        table.add_row(
            f"Storage ({disk['mountpoint']})",
            f"{disk['total_bytes'] / 1073741824:.1f} GB ({disk['fstype']})",
        )

    gpu = data.get("gpu")
    if gpu:
        for g in gpu:
            mem = g.get("memory", "")
            driver = g.get("driver", "")
            detail = g["model"]
            if mem:
                detail += f" ({mem})"
            if driver:
                detail += f" [driver: {driver}]"
            table.add_row("GPU", detail)

    console.print(table)


@app.command()
def processes(
    ctx: typer.Context,
    search: Annotated[
        str | None, typer.Option("--search", "-s", help="Filter by process name.")
    ] = None,
    sort_by: Annotated[
        str, typer.Option("--sort", help="Sort field: cpu, memory, pid, name, runtime.")
    ] = "cpu",
    reverse: Annotated[bool, typer.Option("--reverse", "-r", help="Reverse sort order.")] = False,
    limit: Annotated[
        int | None, typer.Option("--limit", "-n", help="Maximum number of processes to show.")
    ] = None,
) -> None:
    """List running processes with CPU, memory, and runtime details."""
    from preonic.services.process_service import ProcessService

    obj = get_context(ctx)

    try:
        procs = ProcessService.list_processes(search=search, sort_by=sort_by, reverse=not reverse)
    except CommandError as exc:
        print_error(str(exc))
        raise typer.Exit(code=1) from exc

    if limit:
        procs = procs[:limit]

    if obj.json_mode:
        console.print(json.dumps(procs, indent=2, default=str))
        return

    if not procs:
        print_info("No matching processes found.")
        return

    from rich.table import Table

    table = Table(box=None, padding=(0, 1))
    table.add_column("PID", style="bold")
    table.add_column("Name")
    table.add_column("CPU%", justify="right")
    table.add_column("Mem%", justify="right")
    table.add_column("Runtime")
    table.add_column("User")
    table.add_column("Status")

    for p in procs:
        runtime = p["runtime_seconds"]
        hours, rem = divmod(runtime, 3600)
        minutes, seconds = divmod(rem, 60)
        rt = f"{int(hours):02d}:{int(minutes):02d}:{int(seconds):02d}"

        table.add_row(
            str(p["pid"]),
            p["name"],
            f"{p['cpu_percent']:.1f}",
            f"{p['memory_percent']:.1f}",
            rt,
            p["username"],
            p["status"],
        )

    console.print(table)
    print_info(f"Total: {len(procs)} processes")


@app.command()
def environment(ctx: typer.Context) -> None:
    """Display environment variables."""
    obj = get_context(ctx)

    env = dict(sorted(os.environ.items()))

    if obj.json_mode:
        console.print(json.dumps(env, indent=2, default=str))
        return

    from rich.table import Table

    table = Table(box=None, padding=(0, 2))
    table.add_column("Variable", style="bold cyan")
    table.add_column("Value")

    for key, val in env.items():
        table.add_row(key, val)

    console.print(table)


@app.command()
def uptime(ctx: typer.Context) -> None:
    """Show system uptime since last boot."""
    import time

    obj = get_context(ctx)

    boot_time: float | None = None

    try:
        import psutil

        boot_time = psutil.boot_time()
    except (ImportError, AttributeError, OSError):
        pass

    if boot_time is None:
        try:
            with open("/proc/uptime") as f:
                uptime_seconds = float(f.read().split()[0])
            boot_time = time.time() - uptime_seconds
        except (OSError, ValueError, IndexError):
            pass

    if boot_time is None:
        print_error("Unable to determine system uptime")
        raise typer.Exit(code=1)

    uptime_secs = time.time() - boot_time
    days = int(uptime_secs // 86400)
    hours = int((uptime_secs % 86400) // 3600)
    minutes = int((uptime_secs % 3600) // 60)

    readable = f"{days}d {hours}h {minutes}m"

    data = {
        "uptime_seconds": round(uptime_secs),
        "boot_time": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(boot_time)),
        "readable": readable,
    }

    if obj.json_mode:
        console.print(json.dumps(data, indent=2))
        return

    from rich.table import Table

    table = Table(show_header=False, box=None, padding=(0, 2))
    table.add_column("Property", style="bold cyan")
    table.add_column("Value")
    table.add_row("Uptime", readable)
    table.add_row("Boot Time", str(data["boot_time"]))
    console.print(table)
