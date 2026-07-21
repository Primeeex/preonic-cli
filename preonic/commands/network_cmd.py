"""Network commands — ping, dns, ip, ports, discover, interfaces, latency."""

from __future__ import annotations

import json
import statistics
from typing import Annotated

import typer

from preonic.core.context import get_context
from preonic.exceptions import CommandError
from preonic.formatters.output import console, print_error, print_info, print_success

app = typer.Typer(
    invoke_without_command=True,
    help="Network diagnostics: ping, DNS, IP, ports, interfaces.",
)


@app.callback(invoke_without_command=True)
def _main(ctx: typer.Context) -> None:
    if ctx.invoked_subcommand is not None:
        return
    console.print("Use [cyan]'preonic network --help'[/] for available commands.")


@app.command()
def ping(
    ctx: typer.Context,
    host: Annotated[str, typer.Argument(help="Hostname or IP address to ping.")],
    count: Annotated[int, typer.Option("--count", "-c", help="Number of packets.")] = 4,
    timeout: Annotated[
        int, typer.Option("--timeout", "-t", help="Timeout per packet (seconds).")
    ] = 5,
) -> None:
    """Ping a host and show latency statistics."""
    from preonic.services.network_service import NetworkService

    obj = get_context(ctx)

    try:
        result = NetworkService.ping(host, count=count, timeout=timeout)
    except CommandError as exc:
        print_error(str(exc))
        raise typer.Exit(code=1) from exc

    if obj.json_mode:
        console.print(json.dumps(result, indent=2, default=str))
        return

    if "error" in result:
        print_error(f"Ping failed: {result['error']}")
        raise typer.Exit(code=1)

    print_success(f"Ping statistics for {host}:")
    console.print(
        f"  Packets: {result['packets_transmitted']} transmitted, {result['packets_received']} received"
    )
    console.print(f"  Loss: {result['packet_loss']}%")

    if "rtt_min_ms" in result:
        console.print(
            f"  RTT: min={result['rtt_min_ms']}ms, avg={result['rtt_avg_ms']}ms, "
            f"max={result['rtt_max_ms']}ms, stddev={result['rtt_stddev_ms']}ms"
        )


@app.command()
def dns(
    ctx: typer.Context,
    hostname: Annotated[str, typer.Argument(help="Hostname or IP to look up.")],
    record_type: Annotated[
        str,
        typer.Option("--type", "-t", help="Record type: A, AAAA, CNAME, MX, TXT, NS, SOA, PTR."),
    ] = "A",
) -> None:
    """Perform DNS lookups."""
    from preonic.services.dns_service import DNSService

    obj = get_context(ctx)

    try:
        if record_type.upper() == "PTR":
            result = DNSService.reverse_lookup(hostname)
            data: dict[str, str | None] = {"hostname": hostname}
            if result:
                data = {"hostname": hostname, "ptr": result}
            else:
                data = {"hostname": hostname, "ptr": None}

            if obj.json_mode:
                console.print(json.dumps(data, indent=2))
            else:
                if result:
                    print_success(f"PTR: {hostname} → {result}")
                else:
                    print_info(f"No PTR record for {hostname}")
            return

        records = DNSService.lookup(hostname, record_type)
    except CommandError as exc:
        print_error(str(exc))
        raise typer.Exit(code=1) from exc

    if obj.json_mode:
        console.print(json.dumps(records, indent=2, default=str))
        return

    if not records:
        print_info(f"No {record_type} records found for {hostname}")
        return

    from rich.table import Table

    table = Table(box=None, padding=(0, 2))
    table.add_column("Type", style="bold cyan")
    table.add_column("Value")

    for r in records:
        if r["type"] == "MX":
            table.add_row("MX", f"{r['value']} (priority {r['priority']})")
        elif r["type"] == "SOA":
            table.add_row("SOA", f"{r['value']} (rname={r['rname']}, serial={r['serial']})")
        else:
            table.add_row(r["type"], r["value"])

    console.print(table)


@app.command()
def ip(ctx: typer.Context) -> None:
    """Show local and public IP addresses."""
    from preonic.services.network_service import NetworkService

    obj = get_context(ctx)

    local = NetworkService.local_ip()
    public = NetworkService.public_ip()
    gateway = NetworkService.default_gateway()
    dns_servers = NetworkService.dns_servers()

    data = {
        "local_ip": local,
        "public_ip": public,
        "gateway": gateway,
        "dns_servers": dns_servers,
    }

    if obj.json_mode:
        console.print(json.dumps(data, indent=2, default=str))
        return

    from rich.table import Table

    table = Table(show_header=False, box=None, padding=(0, 2))
    table.add_column("Property", style="bold cyan")
    table.add_column("Value")

    table.add_row("Local IP", local)
    table.add_row("Public IP", public or "Unavailable")
    table.add_row("Gateway", gateway or "Unavailable")

    if dns_servers:
        table.add_row("DNS Servers", ", ".join(dns_servers))

    console.print(table)


@app.command()
def ports(
    ctx: typer.Context,
    host: Annotated[str, typer.Argument(help="Hostname or IP address.")],
    port: Annotated[
        str | None, typer.Option("--port", "-p", help="Single port or range (e.g. 80 or 1-1024).")
    ] = None,
    timeout: Annotated[
        float, typer.Option("--timeout", "-t", help="Connection timeout (seconds).")
    ] = 2.0,
) -> None:
    """Scan TCP ports on a host."""
    from preonic.services.port_scanner_service import PortScannerService

    obj = get_context(ctx)

    try:
        if port:
            if "-" in port:
                start, end = port.split("-", 1)
                results = PortScannerService.scan_range(host, int(start), int(end), timeout=timeout)
            else:
                results = PortScannerService.scan(host, [int(port)], timeout=timeout)
        else:
            results = PortScannerService.scan_range(host, 1, 1024, timeout=timeout)
    except (CommandError, ValueError) as exc:
        print_error(str(exc))
        raise typer.Exit(code=1) from exc

    if obj.json_mode:
        console.print(json.dumps(results, indent=2, default=str))
        return

    open_ports = [r for r in results if r["state"] == "open"]
    if not open_ports:
        print_info(f"No open ports found on {host}")
        return

    from rich.table import Table

    table = Table(box=None, padding=(0, 2))
    table.add_column("Port", style="bold")
    table.add_column("State")
    table.add_column("Service")

    for r in open_ports:
        table.add_row(str(r["port"]), r["state"], r.get("service", ""))

    console.print(table)
    print_info(f"Found {len(open_ports)} open port(s) on {host}")


@app.command()
def interfaces(ctx: typer.Context) -> None:
    """Display network interface information."""
    from preonic.services.network_service import NetworkService

    obj = get_context(ctx)

    try:
        ifaces = NetworkService.interfaces()
    except CommandError as exc:
        print_error(str(exc))
        raise typer.Exit(code=1) from exc

    if obj.json_mode:
        console.print(json.dumps(ifaces, indent=2, default=str))
        return

    if not ifaces:
        print_info("No network interfaces found.")
        return

    from rich.table import Table

    table = Table(box=None, padding=(0, 2))
    table.add_column("Interface", style="bold cyan")
    table.add_column("IPv4")
    table.add_column("MAC")
    table.add_column("Status")
    table.add_column("Speed")
    table.add_column("MTU")

    for iface in ifaces:
        status = "[green]UP[/]" if iface["is_up"] else "[red]DOWN[/]"
        speed = f"{iface['speed_mbps']} Mbps" if iface.get("speed_mbps") else ""
        mtu = str(iface["mtu"]) if iface.get("mtu") else ""

        table.add_row(
            iface["name"],
            iface.get("ipv4", ""),
            iface.get("mac", ""),
            status,
            speed,
            mtu,
        )

    console.print(table)


@app.command()
def latency(
    ctx: typer.Context,
    host: Annotated[str, typer.Argument(help="Hostname or IP address to measure.")],
    count: Annotated[int, typer.Option("--count", "-c", help="Number of probes.")] = 4,
    timeout: Annotated[
        int, typer.Option("--timeout", "-t", help="Timeout per probe (seconds).")
    ] = 5,
) -> None:
    """Measure network latency to a host."""
    import socket
    import time

    obj = get_context(ctx)

    times_ms: list[float] = []

    try:
        for _ in range(count):
            start = time.monotonic()
            try:
                sock = socket.create_connection((host, 443), timeout=timeout)
                sock.close()
            except (TimeoutError, OSError):
                try:
                    sock = socket.create_connection((host, 80), timeout=timeout)
                    sock.close()
                except (TimeoutError, OSError):
                    times_ms.append(float("inf"))
                    continue
            elapsed = (time.monotonic() - start) * 1000
            times_ms.append(elapsed)
    except KeyboardInterrupt:
        print_error("Interrupted")
        raise typer.Exit(code=1) from None

    reachable = [t for t in times_ms if t != float("inf")]
    lost = count - len(reachable)

    if not reachable:
        data = {
            "host": host,
            "probes_sent": count,
            "probes_received": 0,
            "packet_loss": 100.0,
        }
        if obj.json_mode:
            console.print(json.dumps(data, indent=2))
        else:
            print_error(f"Host {host} is unreachable ({count}/{count} probes lost)")
        raise typer.Exit(code=1)

    min_ms = min(reachable)
    max_ms = max(reachable)
    avg_ms = statistics.mean(reachable)
    jitter = statistics.stdev(reachable) if len(reachable) > 1 else 0.0

    data = {
        "host": host,
        "probes_sent": count,
        "probes_received": len(reachable),
        "packet_loss": round((lost / count) * 100, 1),
        "min_ms": round(min_ms, 2),
        "max_ms": round(max_ms, 2),
        "avg_ms": round(avg_ms, 2),
        "jitter_ms": round(jitter, 2),
    }

    if obj.json_mode:
        console.print(json.dumps(data, indent=2))
        return

    from rich.table import Table

    print_success(f"Latency to {host}:")
    table = Table(show_header=False, box=None, padding=(0, 2))
    table.add_column("Metric", style="bold cyan")
    table.add_column("Value")
    table.add_row("Min", f"{min_ms:.2f} ms")
    table.add_row("Max", f"{max_ms:.2f} ms")
    table.add_row("Avg", f"{avg_ms:.2f} ms")
    table.add_row("Jitter", f"{jitter:.2f} ms")
    table.add_row("Probes", f"{len(reachable)}/{count} received")
    if lost:
        table.add_row("Loss", f"{(lost / count) * 100:.1f}%")
    console.print(table)
