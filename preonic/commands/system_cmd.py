"""System commands — info, monitor, resources, hardware, processes, environment, uptime."""

from __future__ import annotations

import contextlib
import json
import os
from typing import Annotated

import typer

from preonic.core.context import get_context
from preonic.exceptions import CommandError
from preonic.formatters.output import console, print_error, print_info, print_success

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
        procs = ProcessService.list_processes(sort_by=sort_by)
    except CommandError as exc:
        print_error(str(exc))
        raise typer.Exit(code=1) from exc

    if search:
        procs = [p for p in procs if search.lower() in p.get("name", "").lower()]

    if reverse:
        procs = list(reversed(procs))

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
    table.add_column("User")
    table.add_column("Status")

    for p in procs:
        table.add_row(
            str(p["pid"]),
            p["name"],
            f"{p['cpu_percent']:.1f}",
            f"{p['memory_percent']:.1f}",
            p["user"],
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


# ── battery ───────────────────────────────────────────────────────────


@app.command()
def battery(ctx: typer.Context) -> None:
    """Show battery status if available."""

    obj = get_context(ctx)
    data: dict[str, object] = {}

    try:
        import psutil

        bat = psutil.sensors_battery()
        if bat is None:
            if obj.json_mode:
                console.print(json.dumps({"available": False}))
            else:
                print_info("No battery detected on this system.")
            return
        data = {
            "available": True,
            "percent": bat.percent,
            "power_plugged": bat.power_plugged,
            "secs_left": bat.secsleft if bat.secsleft > 0 else None,
        }
    except (ImportError, AttributeError, OSError):
        path = "/sys/class/power_supply/BAT0"
        try:
            with open(f"{path}/capacity") as f:
                data["percent"] = int(f.read().strip())
            with open(f"{path}/status") as f:
                status = f.read().strip()
            data["power_plugged"] = status == "Charging"
            data["available"] = True
            data["secs_left"] = None
        except (OSError, ValueError):
            if obj.json_mode:
                console.print(json.dumps({"available": False}))
            else:
                print_info("No battery detected on this system.")
            return

    if obj.json_mode:
        console.print(json.dumps(data, indent=2))
        return

    from rich.table import Table

    table = Table(show_header=False, box=None, padding=(0, 2))
    table.add_column("Property", style="bold cyan")
    table.add_column("Value")
    table.add_row("Battery", "Present")
    table.add_row("Charge", f"{data['percent']}%")
    table.add_row("Plugged In", str(data["power_plugged"]))
    secs_left = data.get("secs_left")
    if secs_left is not None:
        mins = int(str(secs_left)) // 60
        table.add_row("Time Left", f"{mins} min")
    console.print(table)
    print_success(f"Battery at {data['percent']}%")


# ── users ─────────────────────────────────────────────────────────────


@app.command()
def users_cmd(ctx: typer.Context) -> None:
    """Show logged-in users."""
    import datetime

    obj = get_context(ctx)
    user_list: list[dict[str, str]] = []

    try:
        import psutil

        for u in psutil.users():
            user_list.append(
                {
                    "user": u.name,
                    "terminal": u.terminal,
                    "host": u.host,
                    "started": datetime.datetime.fromtimestamp(u.started).isoformat()
                    if u.started
                    else "",
                }
            )
    except (ImportError, OSError):
        try:
            import subprocess

            result = subprocess.run(
                ["who"],
                capture_output=True,
                text=True,
                timeout=5,
            )
            for line in result.stdout.strip().splitlines():
                parts = line.split()
                if len(parts) >= 5:
                    user_list.append(
                        {
                            "user": parts[0],
                            "terminal": parts[1],
                            "host": parts[2],
                            "started": f"{parts[3]} {parts[4]}",
                        }
                    )
        except (FileNotFoundError, subprocess.TimeoutExpired, OSError):
            pass

    if obj.json_mode:
        console.print(json.dumps({"users": user_list}, indent=2))
        return

    if not user_list:
        print_info("No users currently logged in.")
        return

    from rich.table import Table

    table = Table(title="Logged-in Users")
    table.add_column("User", style="bold")
    table.add_column("Terminal")
    table.add_column("Host")
    table.add_column("Login Time")
    for u in user_list:
        table.add_row(u["user"], u["terminal"], u["host"], u["started"])
    console.print(table)


# ── disk ──────────────────────────────────────────────────────────────


@app.command()
def disk(ctx: typer.Context) -> None:
    """Show disk usage for mounted filesystems."""
    import shutil

    obj = get_context(ctx)

    def _fmt(n: float) -> str:
        for unit in ("B", "KiB", "MiB", "GiB", "TiB"):
            if abs(n) < 1024:
                return f"{n:.1f} {unit}" if unit != "B" else f"{n} B"
            n /= 1024
        return f"{n:.1f} PiB"

    partitions: list[dict[str, object]] = []
    seen: set[str] = set()

    try:
        import psutil

        for p in psutil.disk_partitions(all=False):
            if p.mountpoint in seen:
                continue
            seen.add(p.mountpoint)
            try:
                usage = psutil.disk_usage(p.mountpoint)
                partitions.append(
                    {
                        "mount": p.mountpoint,
                        "device": p.device,
                        "fstype": p.fstype,
                        "total": usage.total,
                        "used": usage.used,
                        "free": usage.free,
                        "percent": usage.percent,
                    }
                )
            except (PermissionError, OSError):
                continue
    except ImportError:
        st = shutil.disk_usage("/")
        partitions.append(
            {
                "mount": "/",
                "device": "unknown",
                "fstype": "unknown",
                "total": st.total,
                "used": st.used,
                "free": st.free,
                "percent": round(st.used / st.total * 100, 1) if st.total else 0,
            }
        )

    if obj.json_mode:
        console.print(json.dumps({"partitions": partitions}, indent=2))
        return

    from rich.table import Table

    table = Table(title="Disk Usage")
    table.add_column("Mount", style="bold")
    table.add_column("Device")
    table.add_column("Type")
    table.add_column("Total", justify="right")
    table.add_column("Used", justify="right")
    table.add_column("Free", justify="right")
    table.add_column("Use%", justify="right")
    for p in partitions:
        pct = float(str(p["percent"]))
        style = "red" if pct > 90 else "yellow" if pct > 75 else ""
        table.add_row(
            str(p["mount"]),
            str(p["device"]),
            str(p["fstype"]),
            _fmt(int(str(p["total"]))),
            _fmt(int(str(p["used"]))),
            _fmt(int(str(p["free"]))),
            f"[{style}]{pct}%[/]" if style else f"{pct}%",
        )
    console.print(table)


@app.command()
def gpu(ctx: typer.Context) -> None:
    """Show GPU information (NVIDIA via nvidia-smi, AMD/Intel via lspci)."""
    import subprocess

    obj = get_context(ctx)
    gpus: list[dict[str, str]] = []

    try:
        result = subprocess.run(
            [
                "nvidia-smi",
                "--query-gpu=name,memory.total,memory.used,memory.free,driver_version,"
                "temperature.gpu,utilization.gpu",
                "--format=csv,noheader,nounits",
            ],
            capture_output=True,
            text=True,
            timeout=5,
        )
        if result.returncode == 0:
            for line in result.stdout.strip().splitlines():
                parts = [p.strip() for p in line.split(",")]
                entry: dict[str, str] = {
                    "vendor": "NVIDIA",
                    "name": parts[0] if len(parts) > 0 else "Unknown",
                }
                if len(parts) > 1:
                    entry["memory_total_mb"] = parts[1]
                if len(parts) > 2:
                    entry["memory_used_mb"] = parts[2]
                if len(parts) > 3:
                    entry["memory_free_mb"] = parts[3]
                if len(parts) > 4:
                    entry["driver"] = parts[4]
                if len(parts) > 5:
                    entry["temperature_c"] = parts[5]
                if len(parts) > 6:
                    entry["utilization_pct"] = parts[6]
                gpus.append(entry)
    except (FileNotFoundError, subprocess.TimeoutExpired, OSError):
        pass

    if not gpus:
        try:
            result = subprocess.run(
                ["lspci"],
                capture_output=True,
                text=True,
                timeout=5,
            )
            if result.returncode == 0:
                for line in result.stdout.splitlines():
                    lower = line.lower()
                    if "vga" in lower or "3d" in lower or "display" in lower:
                        desc = line.split(": ", 1)[-1] if ": " in line else line
                        vendor = "Unknown"
                        if "nvidia" in lower:
                            vendor = "NVIDIA"
                        elif "amd" in lower or "ati" in lower:
                            vendor = "AMD"
                        elif "intel" in lower:
                            vendor = "Intel"
                        gpus.append({"vendor": vendor, "name": desc})
        except (FileNotFoundError, subprocess.TimeoutExpired, OSError):
            pass

    if obj.json_mode:
        console.print(json.dumps({"gpus": gpus}, indent=2, default=str))
        return

    if not gpus:
        print_info("No GPU detected.")
        return

    from rich.table import Table

    table = Table(title="GPU Information")
    table.add_column("Vendor", style="bold cyan")
    table.add_column("Name")
    table.add_column("Memory", justify="right")
    table.add_column("Temp", justify="right")
    table.add_column("Util", justify="right")
    table.add_column("Driver")

    for g in gpus:
        mem = ""
        if g.get("memory_total_mb"):
            used = g.get("memory_used_mb", "?")
            total = g["memory_total_mb"]
            mem = f"{used}/{total} MB"
        temp = f"{g['temperature_c']}°C" if g.get("temperature_c") else ""
        util = f"{g['utilization_pct']}%" if g.get("utilization_pct") else ""
        table.add_row(
            g.get("vendor", ""),
            g.get("name", ""),
            mem,
            temp,
            util,
            g.get("driver", ""),
        )

    console.print(table)


@app.command()
def temperature(ctx: typer.Context) -> None:
    """Show CPU and thermal sensor temperatures."""
    obj = get_context(ctx)

    temps: list[dict[str, object]] = []

    try:
        import psutil

        if hasattr(psutil, "sensors_temperatures"):
            sensors = psutil.sensors_temperatures()
            for name, entries in sensors.items():
                for entry in entries:
                    current = entry.current
                    high = entry.high
                    critical = entry.critical
                    temps.append(
                        {
                            "sensor": name,
                            "label": entry.label or name,
                            "current_c": round(current, 1) if current else None,
                            "high_c": round(high, 1) if high else None,
                            "critical_c": round(critical, 1) if critical else None,
                        }
                    )
    except (ImportError, AttributeError, OSError):
        pass

    if not temps:
        try:
            with open("/sys/class/thermal/thermal_zone0/temp") as f:
                raw = int(f.read().strip())
            temps.append(
                {
                    "sensor": "thermal_zone0",
                    "label": "CPU",
                    "current_c": round(raw / 1000, 1),
                    "high_c": None,
                    "critical_c": None,
                }
            )
        except (OSError, ValueError):
            pass

    if obj.json_mode:
        console.print(json.dumps({"temperatures": temps}, indent=2, default=str))
        return

    if not temps:
        print_info("No temperature sensors found.")
        return

    from rich.table import Table

    table = Table(title="Temperatures")
    table.add_column("Sensor", style="bold cyan")
    table.add_column("Label")
    table.add_column("Current", justify="right")
    table.add_column("High", justify="right")
    table.add_column("Critical", justify="right")

    for t in temps:
        current = f"{t['current_c']}°C" if t["current_c"] is not None else "N/A"
        high = f"{t['high_c']}°C" if t["high_c"] is not None else "N/A"
        critical = f"{t['critical_c']}°C" if t["critical_c"] is not None else "N/A"
        table.add_row(
            str(t["sensor"]),
            str(t["label"]),
            current,
            high,
            critical,
        )

    console.print(table)


@app.command(name="battery-health")
def battery_health(ctx: typer.Context) -> None:
    """Show detailed battery health information."""
    obj = get_context(ctx)
    data: dict[str, object] = {}

    try:
        import psutil

        bat = psutil.sensors_battery()
        if bat is None:
            if obj.json_mode:
                console.print(json.dumps({"available": False}, indent=2))
            else:
                print_info("No battery detected on this system.")
            return

        data = {
            "available": True,
            "percent": bat.percent,
            "power_plugged": bat.power_plugged,
            "secs_left": bat.secsleft if bat.secsleft > 0 else None,
        }

        sys_path = "/sys/class/power_supply"
        import os

        for name in os.listdir(sys_path) if os.path.isdir(sys_path) else []:
            bat_path = f"{sys_path}/{name}"
            if not os.path.isdir(bat_path):
                continue

            def _read_sys(attr: str, _p: str = bat_path) -> str | None:
                try:
                    with open(f"{_p}/{attr}") as f:
                        return f.read().strip()
                except (OSError, FileNotFoundError):
                    return None

            technology = _read_sys("technology")
            if technology:
                data["technology"] = technology

            manufacturer = _read_sys("manufacturer")
            if manufacturer:
                data["manufacturer"] = manufacturer

            model = _read_sys("model_name")
            if model:
                data["model"] = model

            serial = _read_sys("serial_number")
            if serial:
                data["serial"] = serial

            cycle_count = _read_sys("cycle_count")
            if cycle_count and cycle_count != "0":
                data["cycle_count"] = int(cycle_count)

            voltage = _read_sys("voltage_now")
            if voltage:
                with contextlib.suppress(ValueError, TypeError):
                    data["voltage_v"] = round(int(voltage) / 1_000_000, 3)

            energy = _read_sys("energy_now")
            energy_full = _read_sys("energy_full")
            energy_full_design = _read_sys("energy_full_design")
            if energy and energy_full:
                try:
                    data["energy_wh"] = round(int(energy) / 1_000_000, 2)
                    data["energy_full_wh"] = round(int(energy_full) / 1_000_000, 2)
                    if energy_full_design:
                        data["energy_design_wh"] = round(int(energy_full_design) / 1_000_000, 2)
                        capacity_pct = round(int(energy_full) / int(energy_full_design) * 100, 1)
                        data["capacity_percent"] = capacity_pct
                except (ValueError, TypeError, ZeroDivisionError):
                    pass

            if name.startswith("BAT"):
                break

    except (ImportError, AttributeError, OSError):
        path = "/sys/class/power_supply/BAT0"
        try:
            with open(f"{path}/capacity") as f:
                data["percent"] = int(f.read().strip())
            with open(f"{path}/status") as f:
                status = f.read().strip()
            data["power_plugged"] = status == "Charging"
            data["available"] = True
            data["secs_left"] = None
        except (OSError, ValueError):
            if obj.json_mode:
                console.print(json.dumps({"available": False}, indent=2))
            else:
                print_info("No battery detected on this system.")
            return

    if obj.json_mode:
        console.print(json.dumps(data, indent=2, default=str))
        return

    from rich.table import Table

    table = Table(title="Battery Health", show_header=False, box=None, padding=(0, 2))
    table.add_column("Property", style="bold cyan")
    table.add_column("Value")

    table.add_row("Status", "Present")
    table.add_row("Charge", f"{data['percent']}%")
    table.add_row("Plugged In", str(data["power_plugged"]))

    secs_left = data.get("secs_left")
    if secs_left is not None:
        secs = int(str(secs_left))
        hours = secs // 3600
        mins = (secs % 3600) // 60
        table.add_row("Time Remaining", f"{hours}h {mins}m")

    for key, label in [
        ("technology", "Technology"),
        ("manufacturer", "Manufacturer"),
        ("model", "Model"),
        ("serial", "Serial"),
        ("cycle_count", "Cycle Count"),
        ("voltage_v", "Voltage"),
        ("energy_wh", "Current Energy"),
        ("energy_full_wh", "Full Charge Capacity"),
        ("energy_design_wh", "Design Capacity"),
        ("capacity_percent", "Capacity Health"),
    ]:
        if key in data:
            val = data[key]
            if key == "voltage_v":
                table.add_row(label, f"{val} V")
            elif key in ("energy_wh", "energy_full_wh", "energy_design_wh"):
                table.add_row(label, f"{val} Wh")
            elif key == "capacity_percent":
                table.add_row(label, f"{val}%")
            else:
                table.add_row(label, str(val))

    console.print(table)
