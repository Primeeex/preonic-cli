"""Process commands — list, info, kill, tree, search running processes."""

from __future__ import annotations

import json
from typing import Annotated

import typer

from preonic.core.context import get_context
from preonic.exceptions import CommandError
from preonic.formatters.output import console, print_error, print_info, print_success

app = typer.Typer(
    invoke_without_command=True,
    help="List, inspect, kill, and search running processes.",
)


@app.callback(invoke_without_command=True)
def _main(ctx: typer.Context) -> None:
    if ctx.invoked_subcommand is not None:
        return
    console.print("Use [cyan]'preonic process --help'[/] for available commands.")


@app.command("list")
def list_processes(
    ctx: typer.Context,
    sort: Annotated[
        str, typer.Option("--sort", help="Sort field: cpu, memory, pid, name.")
    ] = "cpu",
    top: Annotated[
        int | None, typer.Option("--top", "-n", help="Show only top N processes.")
    ] = None,
    json_output: Annotated[bool, typer.Option("--json", help="Output as JSON.")] = False,
) -> None:
    """List running processes with resource usage."""
    from preonic.services.process_service import ProcessService

    obj = get_context(ctx)

    try:
        procs = ProcessService.list_processes(sort_by=sort)
    except CommandError as exc:
        print_error(str(exc))
        raise typer.Exit(code=1) from exc

    if top:
        procs = procs[:top]

    if obj.json_mode or json_output:
        typer.echo(json.dumps(procs, indent=2, default=str))
        return

    if not procs:
        print_info("No processes found.")
        return

    from rich.table import Table

    table = Table(box=None, padding=(0, 1))
    table.add_column("PID", style="bold")
    table.add_column("Name")
    table.add_column("Status")
    table.add_column("CPU%", justify="right")
    table.add_column("Mem%", justify="right")
    table.add_column("User")
    table.add_column("Started")

    for p in procs:
        started_short = ""
        if p["started"]:
            started_short = p["started"].replace("T", " ").split("+")[0]
        table.add_row(
            str(p["pid"]),
            p["name"],
            p["status"],
            f"{p['cpu_percent']:.1f}",
            f"{p['memory_percent']:.1f}",
            p["user"],
            started_short,
        )

    console.print(table)
    print_info(f"Total: {len(procs)} processes")


@app.command()
def info(
    ctx: typer.Context,
    pid: Annotated[int, typer.Argument(help="Process ID to inspect.")],
    json_output: Annotated[bool, typer.Option("--json", help="Output as JSON.")] = False,
) -> None:
    """Show detailed information about a process."""
    from preonic.services.process_service import ProcessService

    obj = get_context(ctx)

    try:
        data = ProcessService.get_info(pid)
    except CommandError as exc:
        print_error(str(exc))
        raise typer.Exit(code=1) from exc

    if obj.json_mode or json_output:
        typer.echo(json.dumps(data, indent=2, default=str))
        return

    from rich.table import Table

    table = Table(show_header=False, box=None, padding=(0, 2))
    table.add_column("Property", style="bold cyan")
    table.add_column("Value")

    table.add_row("PID", str(data["pid"]))
    table.add_row("Name", data["name"])
    table.add_row("Status", data["status"])
    table.add_row("User", data["user"])
    table.add_row("CPU%", f"{data['cpu_percent']:.1f}")
    table.add_row("Memory%", f"{data['memory_percent']:.1f}")

    rss = data["memory_rss"]
    if rss < 1024 * 1024:
        table.add_row("RSS", f"{rss / 1024:.1f} KiB")
    else:
        table.add_row("RSS", f"{rss / (1024 * 1024):.1f} MiB")

    vms = data["memory_vms"]
    if vms < 1024 * 1024:
        table.add_row("VMS", f"{vms / 1024:.1f} KiB")
    else:
        table.add_row("VMS", f"{vms / (1024 * 1024):.1f} MiB")

    table.add_row("Threads", str(data["num_threads"]))
    table.add_row("Connections", str(data["connections"]))

    if data["started"]:
        started_fmt = data["started"].replace("T", " ").split("+")[0]
        table.add_row("Started", started_fmt)

    days, rem = divmod(data["runtime_seconds"], 86400)
    hours, rem = divmod(rem, 3600)
    minutes, secs = divmod(rem, 60)
    table.add_row("Runtime", f"{days}d {hours}h {minutes}m {secs}s")

    if data["exe"]:
        table.add_row("Executable", data["exe"])
    if data["command"]:
        table.add_row("Command", data["command"])
    if data["cwd"]:
        table.add_row("CWD", data["cwd"])
    if data["terminal"]:
        table.add_row("Terminal", data["terminal"])

    console.print(table)


@app.command()
def kill(
    ctx: typer.Context,
    pid: Annotated[int, typer.Argument(help="Process ID to terminate.")],
    force: Annotated[bool, typer.Option("--force", "-f", help="Force kill (SIGKILL).")] = False,
    json_output: Annotated[bool, typer.Option("--json", help="Output as JSON.")] = False,
) -> None:
    """Terminate a process by PID."""
    from preonic.services.process_service import ProcessService

    obj = get_context(ctx)

    try:
        result = ProcessService.kill_process(pid, force=force)
    except CommandError as exc:
        print_error(str(exc))
        raise typer.Exit(code=1) from exc

    if obj.json_mode or json_output:
        typer.echo(json.dumps(result, indent=2, default=str))
        return

    signal = result["signal"]
    if result["success"]:
        print_success(f"Sent {signal} to PID {result['pid']} ({result['name']})")
    else:
        print_error(
            f"Sent {signal} to PID {result['pid']} ({result['name']}) — process may still be running"
        )
        raise typer.Exit(code=1)


@app.command()
def tree(
    ctx: typer.Context,
    pid: Annotated[
        int | None, typer.Option("--pid", "-p", help="Root PID (default: show top-level).")
    ] = None,
    json_output: Annotated[bool, typer.Option("--json", help="Output as JSON.")] = False,
) -> None:
    """Show process tree from a given PID or all top-level processes."""
    from preonic.services.process_service import ProcessService

    obj = get_context(ctx)

    try:
        data = ProcessService.get_tree(pid)
    except CommandError as exc:
        print_error(str(exc))
        raise typer.Exit(code=1) from exc

    if obj.json_mode or json_output:
        typer.echo(json.dumps(data, indent=2, default=str))
        return

    from rich.tree import Tree

    def _add_children(parent: Tree, children: list[dict[str, object]]) -> None:
        for child in children:
            label = (
                f"[bold]{child['pid']}[/] {child['name']} "
                f"([green]{child['status']}[/]) "
                f"CPU: {child.get('cpu_percent', 0)}%"
            )
            branch = parent.add(label)
            sub = child.get("children", [])
            if isinstance(sub, list):
                _add_children(branch, sub)

    if "roots" in data:
        console.print("[bold]Process Tree[/]")
        for root in data["roots"]:
            label = (
                f"[bold]{root['pid']}[/] {root['name']} "
                f"([green]{root['status']}[/]) "
                f"CPU: {root.get('cpu_percent', 0)}%"
            )
            tree_node = Tree(label)
            sub = root.get("children", [])
            if isinstance(sub, list):
                _add_children(tree_node, sub)
            console.print(tree_node)
    else:
        label = (
            f"[bold]{data['pid']}[/] {data['name']} "
            f"([green]{data['status']}[/]) "
            f"CPU: {data.get('cpu_percent', 0)}%"
        )
        tree_node = Tree(label)
        sub = data.get("children", [])
        if isinstance(sub, list):
            _add_children(tree_node, sub)
        console.print(tree_node)


@app.command()
def search(
    ctx: typer.Context,
    query: Annotated[
        str, typer.Argument(help="Search term to match against process name or command.")
    ],
    json_output: Annotated[bool, typer.Option("--json", help="Output as JSON.")] = False,
) -> None:
    """Search processes by name or command line."""
    from preonic.services.process_service import ProcessService

    obj = get_context(ctx)

    try:
        results = ProcessService.search(query)
    except CommandError as exc:
        print_error(str(exc))
        raise typer.Exit(code=1) from exc

    if obj.json_mode or json_output:
        typer.echo(json.dumps(results, indent=2, default=str))
        return

    if not results:
        print_info(f"No processes matching '{query}'")
        return

    from rich.table import Table

    table = Table(box=None, padding=(0, 1))
    table.add_column("PID", style="bold")
    table.add_column("Name")
    table.add_column("Status")
    table.add_column("CPU%", justify="right")
    table.add_column("Mem%", justify="right")
    table.add_column("User")

    for p in results:
        table.add_row(
            str(p["pid"]),
            p["name"],
            p["status"],
            f"{p['cpu_percent']:.1f}",
            f"{p['memory_percent']:.1f}",
            p["user"],
        )

    console.print(table)
    print_info(f"Found {len(results)} matching process(es)")
