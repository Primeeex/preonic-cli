"""UUID generation commands — v1, v4, v5, bulk, validate."""

from __future__ import annotations

import json
import uuid
from typing import Annotated

import typer

from preonic.core.context import get_context
from preonic.formatters.output import console, print_error, print_info, print_success

app = typer.Typer(
    name="uuid",
    help="Generate UUIDs (v1, v4, v5), bulk UUIDs, and validate.",
    no_args_is_help=True,
    callback=lambda: None,
)


@app.callback(invoke_without_command=True)
def _main(ctx: typer.Context) -> None:
    if ctx.invoked_subcommand is not None:
        return
    console.print("Use [cyan]'preonic uuid --help'[/] for available commands.")


@app.command()
def v1(
    ctx: typer.Context,
    count: Annotated[int, typer.Option("--count", "-n", help="Number of UUIDs to generate.")] = 1,
) -> None:
    """Generate UUID v1 (time-based)."""
    obj = get_context(ctx)
    uuids = [str(uuid.uuid1()) for _ in range(count)]

    if obj.json_mode:
        console.print(json.dumps({"uuids": uuids}, indent=2))
        return

    from rich.table import Table

    if count == 1:
        console.print(f"  [bold cyan]{uuids[0]}[/]")
        return

    table = Table(box=None, padding=(0, 2))
    table.add_column("#", justify="right", style="dim")
    table.add_column("UUID", style="bold cyan")

    for i, u in enumerate(uuids, 1):
        table.add_row(str(i), u)

    console.print(table)
    print_info(f"Generated {count} UUID v1(s)")


@app.command()
def v4(
    ctx: typer.Context,
    count: Annotated[int, typer.Option("--count", "-n", help="Number of UUIDs to generate.")] = 1,
) -> None:
    """Generate UUID v4 (random)."""
    obj = get_context(ctx)
    uuids = [str(uuid.uuid4()) for _ in range(count)]

    if obj.json_mode:
        console.print(json.dumps({"uuids": uuids}, indent=2))
        return

    from rich.table import Table

    if count == 1:
        console.print(f"  [bold cyan]{uuids[0]}[/]")
        return

    table = Table(box=None, padding=(0, 2))
    table.add_column("#", justify="right", style="dim")
    table.add_column("UUID", style="bold cyan")

    for i, u in enumerate(uuids, 1):
        table.add_row(str(i), u)

    console.print(table)
    print_info(f"Generated {count} UUID v4(s)")


@app.command()
def v5(
    ctx: typer.Context,
    namespace: Annotated[str, typer.Argument(help="Namespace UUID (or: DNS, URL, OID, X500).")],
    name: Annotated[str, typer.Argument(help="Name to hash with the namespace.")],
) -> None:
    """Generate UUID v5 (SHA-1 name-based)."""
    obj = get_context(ctx)

    ns_map = {
        "DNS": uuid.NAMESPACE_DNS,
        "URL": uuid.NAMESPACE_URL,
        "OID": uuid.NAMESPACE_OID,
        "X500": uuid.NAMESPACE_X500,
    }

    if namespace.upper() in ns_map:
        ns = ns_map[namespace.upper()]
    else:
        try:
            ns = uuid.UUID(namespace)
        except ValueError:
            print_error(f"Invalid namespace UUID: {namespace}")
            raise typer.Exit(code=1) from None

    result = uuid.uuid5(ns, name)

    data = {
        "uuid": str(result),
        "namespace": namespace,
        "name": name,
        "version": 5,
    }

    if obj.json_mode:
        console.print(json.dumps(data, indent=2))
        return

    from rich.table import Table

    table = Table(show_header=False, box=None, padding=(0, 2))
    table.add_column("Property", style="bold cyan")
    table.add_column("Value")

    table.add_row("UUID", str(result))
    table.add_row("Namespace", namespace)
    table.add_row("Name", name)
    table.add_row("Version", "5")

    console.print(table)


@app.command()
def bulk(
    ctx: typer.Context,
    count: Annotated[int, typer.Argument(help="Number of UUIDs to generate.")],
    version: Annotated[int, typer.Option("--version", "-v", help="UUID version (1, 4, or 5).")] = 4,
) -> None:
    """Generate multiple random UUIDs."""
    obj = get_context(ctx)

    if version == 1:
        uuids = [str(uuid.uuid1()) for _ in range(count)]
    elif version == 4:
        uuids = [str(uuid.uuid4()) for _ in range(count)]
    else:
        print_error(f"Unsupported UUID version for bulk: {version}")
        raise typer.Exit(code=1)

    if obj.json_mode:
        console.print(json.dumps({"uuids": uuids, "count": count, "version": version}, indent=2))
        return

    from rich.table import Table

    table = Table(box=None, padding=(0, 2))
    table.add_column("#", justify="right", style="dim")
    table.add_column("UUID", style="bold cyan")

    for i, u in enumerate(uuids, 1):
        table.add_row(str(i), u)

    console.print(table)
    print_info(f"Generated {count} UUID v{version}(s)")


@app.command()
def validate(
    ctx: typer.Context,
    value: Annotated[str, typer.Argument(help="UUID string to validate.")],
) -> None:
    """Validate whether a string is a valid UUID."""
    obj = get_context(ctx)

    try:
        parsed = uuid.UUID(value)
        valid = True
        version = parsed.version
        variant = str(parsed.variant)
    except ValueError:
        valid = False
        version = None
        variant = None

    data = {
        "input": value,
        "valid": valid,
        "version": version,
        "variant": variant,
    }

    if obj.json_mode:
        console.print(json.dumps(data, indent=2))
        return

    if valid:
        print_success(f"Valid UUID: {parsed}")
        from rich.table import Table

        table = Table(show_header=False, box=None, padding=(0, 2))
        table.add_column("Property", style="bold cyan")
        table.add_column("Value")
        table.add_row("UUID", str(parsed))
        table.add_row("Version", str(version))
        table.add_row("Variant", variant)
        console.print(table)
    else:
        print_error(f"Invalid UUID: {value}")
        raise typer.Exit(code=1)
