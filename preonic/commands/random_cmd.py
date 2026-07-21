"""Random commands — random number, string, bytes, color, password."""

from __future__ import annotations

import json
import random
import string
from typing import Annotated

import typer

from preonic.core.context import get_context
from preonic.formatters.output import console, print_error, print_info

app = typer.Typer(
    name="random",
    help="Generate random numbers, strings, bytes, colors, and passwords.",
    no_args_is_help=True,
    callback=lambda: None,
)


@app.callback(invoke_without_command=True)
def _main(ctx: typer.Context) -> None:
    if ctx.invoked_subcommand is not None:
        return
    console.print("Use [cyan]'preonic random --help'[/] for available commands.")


@app.command()
def number(
    ctx: typer.Context,
    min_val: Annotated[int, typer.Option("--min", help="Minimum value.")] = 0,
    max_val: Annotated[int, typer.Option("--max", help="Maximum value.")] = 100,
    count: Annotated[int, typer.Option("--count", "-n", help="How many to generate.")] = 1,
) -> None:
    """Generate a random number within a range."""
    obj = get_context(ctx)

    if min_val > max_val:
        console.print("[red]Error: --min must be <= --max[/]")
        raise typer.Exit(code=1)

    numbers = [random.randint(min_val, max_val) for _ in range(count)]

    data = {
        "numbers": numbers,
        "min": min_val,
        "max": max_val,
        "count": count,
    }

    if obj.json_mode:
        console.print(json.dumps(data, indent=2))
        return

    if count == 1:
        console.print(f"  [bold cyan]{numbers[0]}[/]")
        return

    from rich.table import Table

    table = Table(box=None, padding=(0, 2))
    table.add_column("#", justify="right", style="dim")
    table.add_column("Number", style="bold cyan")

    for i, n in enumerate(numbers, 1):
        table.add_row(str(i), str(n))

    console.print(table)


@app.command(name="string")
def gen_string(
    ctx: typer.Context,
    length: Annotated[int, typer.Argument(help="Length of the string.")] = 16,
    charset: Annotated[
        str,
        typer.Option(
            "--charset",
            "-c",
            help="Character set: alnum, alpha, digits, hex, printable.",
        ),
    ] = "alnum",
    count: Annotated[int, typer.Option("--count", "-n", help="How many to generate.")] = 1,
) -> None:
    """Generate a random string."""
    obj = get_context(ctx)

    charsets = {
        "alnum": string.ascii_letters + string.digits,
        "alpha": string.ascii_letters,
        "digits": string.digits,
        "hex": string.hexdigits[:16],
        "printable": string.printable.strip(),
    }

    pool = charsets.get(charset, charset)
    if not pool:
        console.print("[red]Error: empty character pool[/]")
        raise typer.Exit(code=1)

    results = ["".join(random.choices(pool, k=length)) for _ in range(count)]

    data = {
        "strings": results,
        "length": length,
        "charset": charset,
        "count": count,
    }

    if obj.json_mode:
        console.print(json.dumps(data, indent=2))
        return

    from rich.table import Table

    table = Table(box=None, padding=(0, 2))
    table.add_column("#", justify="right", style="dim")
    table.add_column("String", style="bold cyan")

    for i, s in enumerate(results, 1):
        table.add_row(str(i), s)

    console.print(table)


@app.command(name="bytes")
def gen_bytes(
    ctx: typer.Context,
    count: Annotated[int, typer.Argument(help="Number of random bytes.")] = 16,
    encoding: Annotated[
        str, typer.Option("--encoding", "-e", help="Output encoding: hex, base64, raw.")
    ] = "hex",
) -> None:
    """Generate random bytes."""
    obj = get_context(ctx)

    raw = random.randbytes(count)

    if encoding == "hex":
        output = raw.hex()
    elif encoding == "base64":
        import base64

        output = base64.b64encode(raw).decode("ascii")
    elif encoding == "raw":
        output = raw.decode("latin-1")
    else:
        output = raw.hex()

    data = {
        "bytes": output,
        "encoding": encoding,
        "length": count,
    }

    if obj.json_mode:
        console.print(json.dumps(data, indent=2))
        return

    from rich.table import Table

    table = Table(show_header=False, box=None, padding=(0, 2))
    table.add_column("Property", style="bold cyan")
    table.add_column("Value")

    table.add_row("Encoding", encoding)
    table.add_row("Length", f"{count} bytes")
    table.add_row("Output", output)

    console.print(table)


@app.command()
def color(
    ctx: typer.Context,
    fmt: Annotated[
        str, typer.Option("--format", "-f", help="Color format: hex, rgb, hsl.")
    ] = "hex",
    count: Annotated[int, typer.Option("--count", "-n", help="How many colors.")] = 1,
) -> None:
    """Generate random colors."""
    obj = get_context(ctx)

    results = []
    for _ in range(count):
        r = random.randint(0, 255)
        g = random.randint(0, 255)
        b = random.randint(0, 255)

        if fmt == "hex":
            results.append(f"#{r:02x}{g:02x}{b:02x}")
        elif fmt == "rgb":
            results.append(f"rgb({r}, {g}, {b})")
        elif fmt == "hsl":
            import colorsys

            hue, lightness, saturation = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
            results.append(
                f"hsl({hue * 360:.0f}°, {saturation * 100:.0f}%, {lightness * 100:.0f}%)"
            )
        else:
            results.append(f"#{r:02x}{g:02x}{b:02x}")

    data = {"colors": results, "format": fmt, "count": count}

    if obj.json_mode:
        console.print(json.dumps(data, indent=2))
        return

    from rich.table import Table

    table = Table(box=None, padding=(0, 2))
    table.add_column("#", justify="right", style="dim")
    table.add_column("Color", style="bold")

    for i, c in enumerate(results, 1):
        style = f"color({c})" if fmt == "hex" else ""
        table.add_row(str(i), f"[{style}]{c}[/]" if style else c)

    console.print(table)


@app.command()
def password(
    ctx: typer.Context,
    length: Annotated[int, typer.Option("--length", "-l", help="Length of each password.")] = 16,
    no_symbols: Annotated[bool, typer.Option("--no-symbols", help="Exclude symbols.")] = False,
    no_numbers: Annotated[bool, typer.Option("--no-numbers", help="Exclude numbers.")] = False,
    count: Annotated[
        int, typer.Option("--count", "-n", help="Number of passwords to generate.")
    ] = 1,
) -> None:
    """Generate secure random passwords (shortcut for password generation)."""
    from preonic.services.password import PasswordService

    obj = get_context(ctx)

    try:
        passwords = PasswordService.generate(
            length=length,
            numbers=not no_numbers,
            symbols=not no_symbols,
            count=count,
        )
    except Exception as exc:
        print_error(f"Failed to generate passwords: {exc}")
        raise typer.Exit(code=1) from exc

    if not passwords:
        print_error("No passwords generated")
        raise typer.Exit(code=1)

    data = {
        "passwords": [str(p) for p in passwords],
        "length": length,
        "count": count,
    }

    if obj.json_mode:
        console.print(json.dumps(data, indent=2))
        return

    from rich.table import Table

    table = Table(box=None, padding=(0, 2))
    table.add_column("#", justify="right", style="dim")
    table.add_column("Password", style="bold cyan")

    for i, pwd in enumerate(passwords, 1):
        table.add_row(str(i), str(pwd))

    console.print(table)
    print_info(f"Generated {count} password(s)")
