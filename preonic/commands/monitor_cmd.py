"""Monitor commands — live system monitoring dashboards for CPU, memory, disk, and network."""

from __future__ import annotations

import json
import time
from typing import Annotated, Any

import typer

from preonic.core.context import get_context
from preonic.exceptions import CommandError
from preonic.formatters.output import console, print_error

app = typer.Typer(
    name="monitor",
    help="Real-time system monitoring dashboards.",
    callback=lambda: None,
)


@app.callback(invoke_without_command=True)
def _main(ctx: typer.Context) -> None:
    if ctx.invoked_subcommand is not None:
        return
    console.print("Use [cyan]'preonic monitor --help'[/] for available commands.")


# ── helpers ────────────────────────────────────────────────────────────


def _fmt_bytes(n: float) -> str:
    """Format a byte count into a human-readable string."""
    for unit in ("B", "KiB", "MiB", "GiB", "TiB"):
        if abs(n) < 1024:
            return f"{n:.1f} {unit}" if unit != "B" else f"{n} B"
        n /= 1024
    return f"{n:.1f} PiB"


def _pct_style(val: float) -> str:
    """Return a Rich style string based on a percentage value."""
    if val < 50:
        return "green"
    if val < 80:
        return "yellow"
    return "red"


def _build_dashboard(snapshot: dict[str, Any]) -> Any:
    """Render a full-system snapshot as a Rich renderable."""
    from rich.columns import Columns
    from rich.console import Group
    from rich.panel import Panel
    from rich.table import Table
    from rich.text import Text

    # ── CPU panel ──
    cpu_pct = float(str(snapshot.get("cpu_percent", 0)))
    cpu_table = Table(show_header=False, box=None, padding=(0, 1))
    cpu_table.add_column("Metric", style="bold cyan")
    cpu_table.add_column("Value")
    cpu_table.add_row("Usage", Text(f"{cpu_pct}%", style=_pct_style(cpu_pct)))
    load_avg = snapshot.get("load_average", [])
    cpu_table.add_row(
        "Load Avg",
        ", ".join(str(v) for v in load_avg),
    )
    cpu_panel = Panel(cpu_table, title="CPU", border_style="cyan")

    # ── Memory panel ──
    mem = snapshot.get("memory", {})
    mem_used = float(str(mem.get("used_bytes", 0)))
    mem_total = float(str(mem.get("total_bytes", 0)))
    mem_pct = float(str(mem.get("percent", 0)))
    mem_table = Table(show_header=False, box=None, padding=(0, 1))
    mem_table.add_column("Metric", style="bold cyan")
    mem_table.add_column("Value")
    mem_table.add_row("Usage", Text(f"{mem_pct}%", style=_pct_style(mem_pct)))
    mem_table.add_row("Used / Total", f"{_fmt_bytes(mem_used)} / {_fmt_bytes(mem_total)}")
    mem_panel = Panel(mem_table, title="Memory", border_style="magenta")

    # ── Disk panel ──
    disk = snapshot.get("disk", {})
    disk_used = float(str(disk.get("used_bytes", 0)))
    disk_total = float(str(disk.get("total_bytes", 0)))
    disk_pct = float(str(disk.get("percent", 0)))
    disk_table = Table(show_header=False, box=None, padding=(0, 1))
    disk_table.add_column("Metric", style="bold cyan")
    disk_table.add_column("Value")
    disk_table.add_row("Usage", Text(f"{disk_pct}%", style=_pct_style(disk_pct)))
    disk_table.add_row("Used / Total", f"{_fmt_bytes(disk_used)} / {_fmt_bytes(disk_total)}")
    disk_panel = Panel(disk_table, title="Disk", border_style="green")

    # ── Network panel ──
    net = snapshot.get("network", {})
    net_table = Table(show_header=False, box=None, padding=(0, 1))
    net_table.add_column("Metric", style="bold cyan")
    net_table.add_column("Value")
    net_table.add_row("Sent", _fmt_bytes(float(str(net.get("bytes_sent", 0)))))
    net_table.add_row("Received", _fmt_bytes(float(str(net.get("bytes_recv", 0)))))
    net_table.add_row("Connections", str(snapshot.get("process_count", "")))
    net_panel = Panel(net_table, title="Network", border_style="yellow")

    # ── build renderable ──
    top_row = Columns([cpu_panel, mem_panel], expand=True)
    bot_row = Columns([disk_panel, net_panel], expand=True)
    return Group(top_row, bot_row)


def _build_cpu_panel(info: dict[str, Any]) -> Any:
    """Render CPU-specific info as a Rich renderable."""
    from rich.panel import Panel
    from rich.table import Table
    from rich.text import Text

    table = Table(show_header=False, box=None, padding=(0, 1))
    table.add_column("Metric", style="bold cyan")
    table.add_column("Value")

    overall = float(str(info.get("overall_percent", 0)))
    table.add_row("Overall", Text(f"{overall}%", style=_pct_style(overall)))

    per_core = info.get("per_core_percent", [])
    for idx, val in enumerate(per_core):
        v = float(str(val))
        table.add_row(f"Core {idx}", Text(f"{v}%", style=_pct_style(v)))

    load = info.get("load_average", [])
    table.add_row("Load Avg", ", ".join(str(v) for v in load))

    freq = info.get("frequency_mhz", {})
    current = float(str(freq.get("current", 0)))
    if current > 0:
        table.add_row("Frequency", f"{current} MHz")

    cores = info.get("core_count", {})
    table.add_row(
        "Cores",
        f"{cores.get('physical', 0)} physical / {cores.get('logical', 0)} logical",
    )

    return Panel(table, title="CPU Monitor", border_style="cyan")


def _build_memory_panel(info: dict[str, Any]) -> Any:
    """Render memory-specific info as a Rich renderable."""
    from rich.panel import Panel
    from rich.table import Table
    from rich.text import Text

    virt = info.get("virtual", {})
    swap = info.get("swap", {})

    table = Table(show_header=False, box=None, padding=(0, 1))
    table.add_column("Metric", style="bold cyan")
    table.add_column("Value")

    pct = float(str(virt.get("percent", 0)))
    table.add_row("Usage", Text(f"{pct}%", style=_pct_style(pct)))
    table.add_row("Total", _fmt_bytes(float(str(virt.get("total_bytes", 0)))))
    table.add_row("Used", _fmt_bytes(float(str(virt.get("used_bytes", 0)))))
    table.add_row("Free", _fmt_bytes(float(str(virt.get("free_bytes", 0)))))
    table.add_row("Available", _fmt_bytes(float(str(virt.get("available_bytes", 0)))))
    table.add_row("Cached", _fmt_bytes(float(str(virt.get("cached_bytes", 0)))))
    table.add_row("Buffers", _fmt_bytes(float(str(virt.get("buffers_bytes", 0)))))

    swap_total = float(str(swap.get("total_bytes", 0)))
    if swap_total > 0:
        table.add_row("Swap Total", _fmt_bytes(swap_total))
        table.add_row("Swap Used", _fmt_bytes(float(str(swap.get("used_bytes", 0)))))
        swap_pct = float(str(swap.get("percent", 0)))
        table.add_row("Swap %", Text(f"{swap.get('percent', 0)}%", style=_pct_style(swap_pct)))

    return Panel(table, title="Memory Monitor", border_style="magenta")


def _build_disk_panel(info: dict[str, Any]) -> Any:
    """Render disk-specific info as a Rich renderable."""
    from rich.panel import Panel
    from rich.table import Table

    parts = info.get("partitions", [])
    table = Table(box=None, padding=(0, 1))
    table.add_column("Mount", style="bold")
    table.add_column("Device")
    table.add_column("Type")
    table.add_column("Total", justify="right")
    table.add_column("Used", justify="right")
    table.add_column("Free", justify="right")
    table.add_column("Use%", justify="right")

    for p in parts:
        pct = float(str(p.get("percent", 0)))
        style = _pct_style(pct)
        table.add_row(
            str(p.get("mountpoint", "")),
            str(p.get("device", "")),
            str(p.get("fstype", "")),
            _fmt_bytes(float(str(p.get("total_bytes", 0)))),
            _fmt_bytes(float(str(p.get("used_bytes", 0)))),
            _fmt_bytes(float(str(p.get("free_bytes", 0)))),
            f"[{style}]{pct}%[/]",
        )

    return Panel(table, title="Disk Monitor", border_style="green")


def _build_network_panel(info: dict[str, Any]) -> Any:
    """Render network-specific info as a Rich renderable."""
    from rich.panel import Panel
    from rich.table import Table

    table = Table(show_header=False, box=None, padding=(0, 1))
    table.add_column("Metric", style="bold cyan")
    table.add_column("Value")

    table.add_row("Bytes Sent", _fmt_bytes(float(str(info.get("bytes_sent", 0)))))
    table.add_row("Bytes Received", _fmt_bytes(float(str(info.get("bytes_recv", 0)))))
    table.add_row("Packets Sent", str(info.get("packets_sent", 0)))
    table.add_row("Packets Received", str(info.get("packets_recv", 0)))
    table.add_row("Connections", str(info.get("connections_count", 0)))

    for iface in info.get("interfaces", []):
        table.add_row(f"Interface ({iface.get('name', '')})", str(iface.get("ipv4", "")))

    return Panel(table, title="Network Monitor", border_style="yellow")


# ── commands ───────────────────────────────────────────────────────────


@app.command()
def system(
    ctx: typer.Context,
    interval: Annotated[
        int, typer.Option("--interval", "-i", help="Refresh interval in seconds.")
    ] = 5,
    count: Annotated[
        int, typer.Option("--count", "-n", help="Number of snapshots (0 = infinite).")
    ] = 1,
) -> None:
    """Full system snapshot dashboard."""
    from preonic.services.monitor_service import MonitorService

    obj = get_context(ctx)

    if obj.json_mode:
        snap = MonitorService.get_system_snapshot()
        typer.echo(json.dumps(snap, indent=2, default=str))
        return

    try:
        from rich.live import Live

        iterations = count if count > 0 else -1
        remaining = iterations

        with Live(
            _build_dashboard(MonitorService.get_system_snapshot()),
            refresh_per_second=2,
        ) as live:
            while remaining != 0:
                time.sleep(interval)
                live.update(_build_dashboard(MonitorService.get_system_snapshot()))
                if remaining > 0:
                    remaining -= 1
    except CommandError as exc:
        print_error(str(exc))
        raise typer.Exit(code=1) from exc
    except KeyboardInterrupt:
        pass


@app.command()
def cpu(
    ctx: typer.Context,
    interval: Annotated[
        int, typer.Option("--interval", "-i", help="Refresh interval in seconds.")
    ] = 5,
    count: Annotated[
        int, typer.Option("--count", "-n", help="Number of snapshots (0 = infinite).")
    ] = 1,
) -> None:
    """CPU-specific monitoring dashboard."""
    from preonic.services.monitor_service import MonitorService

    obj = get_context(ctx)

    if obj.json_mode:
        data = MonitorService.get_cpu_info()
        typer.echo(json.dumps(data, indent=2, default=str))
        return

    try:
        from rich.live import Live

        iterations = count if count > 0 else -1
        remaining = iterations

        with Live(
            _build_cpu_panel(MonitorService.get_cpu_info()),
            refresh_per_second=2,
        ) as live:
            while remaining != 0:
                time.sleep(interval)
                live.update(_build_cpu_panel(MonitorService.get_cpu_info()))
                if remaining > 0:
                    remaining -= 1
    except CommandError as exc:
        print_error(str(exc))
        raise typer.Exit(code=1) from exc
    except KeyboardInterrupt:
        pass


@app.command()
def memory(
    ctx: typer.Context,
    interval: Annotated[
        int, typer.Option("--interval", "-i", help="Refresh interval in seconds.")
    ] = 5,
    count: Annotated[
        int, typer.Option("--count", "-n", help="Number of snapshots (0 = infinite).")
    ] = 1,
) -> None:
    """Memory-specific monitoring dashboard."""
    from preonic.services.monitor_service import MonitorService

    obj = get_context(ctx)

    if obj.json_mode:
        data = MonitorService.get_memory_info()
        typer.echo(json.dumps(data, indent=2, default=str))
        return

    try:
        from rich.live import Live

        iterations = count if count > 0 else -1
        remaining = iterations

        with Live(
            _build_memory_panel(MonitorService.get_memory_info()),
            refresh_per_second=2,
        ) as live:
            while remaining != 0:
                time.sleep(interval)
                live.update(_build_memory_panel(MonitorService.get_memory_info()))
                if remaining > 0:
                    remaining -= 1
    except CommandError as exc:
        print_error(str(exc))
        raise typer.Exit(code=1) from exc
    except KeyboardInterrupt:
        pass


@app.command()
def disk(
    ctx: typer.Context,
    interval: Annotated[
        int, typer.Option("--interval", "-i", help="Refresh interval in seconds.")
    ] = 5,
    count: Annotated[
        int, typer.Option("--count", "-n", help="Number of snapshots (0 = infinite).")
    ] = 1,
) -> None:
    """Disk usage monitoring dashboard."""
    from preonic.services.monitor_service import MonitorService

    obj = get_context(ctx)

    if obj.json_mode:
        data = MonitorService.get_disk_info()
        typer.echo(json.dumps(data, indent=2, default=str))
        return

    try:
        from rich.live import Live

        iterations = count if count > 0 else -1
        remaining = iterations

        with Live(
            _build_disk_panel(MonitorService.get_disk_info()),
            refresh_per_second=2,
        ) as live:
            while remaining != 0:
                time.sleep(interval)
                live.update(_build_disk_panel(MonitorService.get_disk_info()))
                if remaining > 0:
                    remaining -= 1
    except CommandError as exc:
        print_error(str(exc))
        raise typer.Exit(code=1) from exc
    except KeyboardInterrupt:
        pass


@app.command()
def network(
    ctx: typer.Context,
    interval: Annotated[
        int, typer.Option("--interval", "-i", help="Refresh interval in seconds.")
    ] = 5,
    count: Annotated[
        int, typer.Option("--count", "-n", help="Number of snapshots (0 = infinite).")
    ] = 1,
) -> None:
    """Network I/O monitoring dashboard."""
    from preonic.services.monitor_service import MonitorService

    obj = get_context(ctx)

    if obj.json_mode:
        data = MonitorService.get_network_info()
        typer.echo(json.dumps(data, indent=2, default=str))
        return

    try:
        from rich.live import Live

        iterations = count if count > 0 else -1
        remaining = iterations

        with Live(
            _build_network_panel(MonitorService.get_network_info()),
            refresh_per_second=2,
        ) as live:
            while remaining != 0:
                time.sleep(interval)
                live.update(_build_network_panel(MonitorService.get_network_info()))
                if remaining > 0:
                    remaining -= 1
    except CommandError as exc:
        print_error(str(exc))
        raise typer.Exit(code=1) from exc
    except KeyboardInterrupt:
        pass
