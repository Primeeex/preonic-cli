"""Network commands — ping, dns, ip, ports, interfaces, whois, latency, traceroute."""

from __future__ import annotations

import contextlib
import json
import statistics
from typing import Annotated

import typer

from preonic.core.context import get_context
from preonic.exceptions import CommandError
from preonic.formatters.output import console, print_error, print_info, print_success

app = typer.Typer(
    invoke_without_command=True,
    help="Network diagnostics: ping, DNS, IP, ports, interfaces, whois, latency, traceroute.",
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
    start: Annotated[int | None, typer.Option("--start", help="Start of port range.")] = None,
    end: Annotated[int | None, typer.Option("--end", help="End of port range.")] = None,
    timeout: Annotated[
        float, typer.Option("--timeout", "-t", help="Connection timeout (seconds).")
    ] = 2.0,
) -> None:
    """Scan TCP ports on a host."""
    from preonic.services.port_scanner_service import PortScannerService

    obj = get_context(ctx)

    try:
        if start is not None and end is not None:
            results = PortScannerService.scan_range(host, start, end, timeout=timeout)
        elif port:
            if "-" in port:
                p_start, p_end = port.split("-", 1)
                results = PortScannerService.scan_range(
                    host, int(p_start), int(p_end), timeout=timeout
                )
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
    count: Annotated[int, typer.Option("--count", "-c", help="Number of probes.")] = 5,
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
            start = time.perf_counter()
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
            elapsed = (time.perf_counter() - start) * 1000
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
    med_ms = statistics.median(reachable)

    data = {
        "host": host,
        "probes_sent": count,
        "probes_received": len(reachable),
        "packet_loss": round((lost / count) * 100, 1),
        "min_ms": round(min_ms, 2),
        "max_ms": round(max_ms, 2),
        "avg_ms": round(avg_ms, 2),
        "median_ms": round(med_ms, 2),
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
    table.add_row("Median", f"{med_ms:.2f} ms")
    table.add_row("Probes", f"{len(reachable)}/{count} received")
    if lost:
        table.add_row("Loss", f"{(lost / count) * 100:.1f}%")
    console.print(table)


@app.command()
def whois(
    ctx: typer.Context,
    domain: Annotated[str, typer.Argument(help="Domain name to look up.")],
    json_output: Annotated[bool, typer.Option("--json", help="Output as JSON.")] = False,
) -> None:
    """Perform a WHOIS lookup on a domain."""
    import socket

    obj = get_context(ctx)

    try:
        sock = socket.create_connection(("whois.iana.org", 43), timeout=10)
        sock.sendall((domain + "\r\n").encode())
        response = b""
        while True:
            chunk = sock.recv(4096)
            if not chunk:
                break
            response += chunk
        sock.close()
    except (TimeoutError, OSError) as exc:
        print_error(f"WHOIS lookup failed: {exc}")
        raise typer.Exit(code=1) from exc

    text = response.decode(errors="replace").strip()

    if not text:
        print_error(f"No WHOIS data returned for {domain}")
        raise typer.Exit(code=1)

    if obj.json_mode or json_output:
        console.print(json.dumps({"domain": domain, "response": text}, indent=2))
        return

    print_success(f"WHOIS record for {domain}:")
    console.print(text)


@app.command()
def traceroute(
    ctx: typer.Context,
    host: Annotated[str, typer.Argument(help="Hostname or IP address to trace.")],
    max_hops: Annotated[int, typer.Option("--max-hops", help="Maximum number of hops.")] = 30,
    timeout: Annotated[int, typer.Option("--timeout", "-t", help="Timeout per hop (seconds).")] = 2,
    json_output: Annotated[bool, typer.Option("--json", help="Output as JSON.")] = False,
) -> None:
    """Perform a traceroute to a host using UDP with ICMP fallback."""
    import platform
    import socket
    import subprocess

    obj = get_context(ctx)

    hops: list[dict[str, str | None]] = []

    # Attempt raw UDP traceroute first
    try:
        dest_ip = socket.gethostbyname(host)
    except socket.gaierror as exc:
        print_error(f"Cannot resolve {host}: {exc}")
        raise typer.Exit(code=1) from exc

    raw_failed = False
    try:
        recv_sock = socket.socket(socket.AF_INET, socket.SOCK_RAW, socket.IPPROTO_ICMP)
        recv_sock.settimeout(timeout)
    except (PermissionError, OSError):
        raw_failed = True

    if not raw_failed:
        try:
            for ttl in range(1, max_hops + 1):
                send_sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM, socket.IPPROTO_UDP)
                send_sock.setsockopt(socket.IPPROTO_IP, socket.IP_TTL, ttl)
                send_sock.settimeout(timeout)
                send_sock.bind(("", 0))
                dest_port = 33434 + ttl
                send_sock.sendto(b"", (dest_ip, dest_port))

                hop_ip = None
                hop_name = None
                hop_times: list[float] = []

                for _ in range(3):
                    try:
                        _data, addr = recv_sock.recvfrom(512)
                        hop_ip = addr[0]
                        hop_times.append(round(timeout * 1000, 2))
                    except (TimeoutError, OSError):
                        hop_times.append(0.0)

                if hop_ip:
                    try:
                        hop_name = socket.gethostbyaddr(hop_ip)[0]
                    except (socket.herror, socket.gaierror, OSError):
                        hop_name = None

                hop_entry: dict[str, str | None] = {
                    "ttl": str(ttl),
                    "ip": hop_ip,
                    "hostname": hop_name,
                    "rtt1": str(hop_times[0]) if hop_times[0] else None,
                    "rtt2": str(hop_times[1]) if len(hop_times) > 1 and hop_times[1] else None,
                    "rtt3": str(hop_times[2]) if len(hop_times) > 2 and hop_times[2] else None,
                }
                hops.append(hop_entry)

                if hop_ip == dest_ip:
                    break

                send_sock.close()
        except KeyboardInterrupt:
            print_error("Interrupted")
            raise typer.Exit(code=1) from None
        finally:
            recv_sock.close()
            with contextlib.suppress(UnboundLocalError, OSError):
                send_sock.close()
    else:
        # Fallback to system traceroute/tracert
        system = platform.system().lower()
        if system == "windows":
            cmd = ["tracert", "-w", str(timeout * 1000), "-h", str(max_hops), host]
        else:
            cmd = ["traceroute", "-m", str(max_hops), "-w", str(timeout), host]

        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=(max_hops * timeout) + 10,
            )
        except FileNotFoundError:
            print_error(
                "Raw sockets require elevated privileges and the system traceroute "
                "command was not found."
            )
            raise typer.Exit(code=1) from None

        for line in result.stdout.splitlines():
            parts = line.split()
            if not parts or parts[0] in ("traceroute", "Tracing", "over"):
                continue
            ttl_val = parts[0]
            ip_val = None
            hostname_val = None
            rtt_vals = [p for p in parts[1:] if p not in ("ms", "*")]

            if len(parts) > 1 and ("." in parts[1] or parts[1] == "*"):
                ip_val = parts[1] if parts[1] != "*" else None

            hop_entry = {
                "ttl": ttl_val,
                "ip": ip_val,
                "hostname": hostname_val,
                "rtt1": rtt_vals[0] if len(rtt_vals) > 0 else None,
                "rtt2": rtt_vals[1] if len(rtt_vals) > 1 else None,
                "rtt3": rtt_vals[2] if len(rtt_vals) > 2 else None,
            }
            hops.append(hop_entry)

        if result.returncode != 0 and not hops:
            print_error(f"Traceroute failed: {result.stderr.strip()}")
            raise typer.Exit(code=1)

    if obj.json_mode or json_output:
        console.print(json.dumps({"host": host, "dest_ip": dest_ip, "hops": hops}, indent=2))
        return

    from rich.table import Table

    print_success(f"Traceroute to {host} ({dest_ip}):")
    table = Table(box=None, padding=(0, 2))
    table.add_column("TTL", style="bold")
    table.add_column("Host")
    table.add_column("IP")
    table.add_column("RTT 1")
    table.add_column("RTT 2")
    table.add_column("RTT 3")

    for hop in hops:
        name = hop["hostname"] or "*"
        ip = hop["ip"] or "*"
        rtt1 = f"{hop['rtt1']} ms" if hop["rtt1"] else "*"
        rtt2 = f"{hop['rtt2']} ms" if hop["rtt2"] else "*"
        rtt3 = f"{hop['rtt3']} ms" if hop["rtt3"] else "*"
        table.add_row(hop["ttl"], name, ip, rtt1, rtt2, rtt3)

    console.print(table)
