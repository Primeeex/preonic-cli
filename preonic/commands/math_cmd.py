"""Math commands — calculations, primes, factorials, and base conversion."""

from __future__ import annotations

import json as json_mod
from typing import Annotated

import typer

from preonic.core.context import get_context
from preonic.formatters.output import console, print_error, print_success

app = typer.Typer(
    invoke_without_command=True,
    help="Math utilities: calculations, primes, factorials, and base conversion.",
)


@app.callback(invoke_without_command=True)
def _main(ctx: typer.Context) -> None:
    if ctx.invoked_subcommand is not None:
        return
    console.print("Use [cyan]'preonic math --help'[/] for available commands.")


@app.command()
def calc(
    ctx: typer.Context,
    expression: Annotated[str, typer.Argument(help="Math expression to evaluate.")],
) -> None:
    """Evaluate a math expression."""
    from preonic.services.math_service import MathService

    obj = get_context(ctx)

    try:
        result = MathService.evaluate(expression)
    except Exception as exc:
        print_error(f"Failed to evaluate expression: {exc}")
        raise typer.Exit(code=1) from exc

    data = {"expression": expression, "result": result}

    if obj.json_mode:
        console.print(json_mod.dumps(data, indent=2))
        return

    from rich.table import Table

    table = Table(show_header=False, box=None, padding=(0, 2))
    table.add_column("Property", style="bold cyan")
    table.add_column("Value")
    table.add_row("Expression", expression)
    table.add_row("Result", f"{result}")
    console.print(table)
    print_success(f"{expression} = {result}")


@app.command()
def prime(
    ctx: typer.Context,
    number: Annotated[int, typer.Argument(help="Number to check / upper bound.")],
    list_flag: Annotated[
        bool, typer.Option("--list", "-l", help="List all primes up to the number.")
    ] = False,
) -> None:
    """Check if a number is prime, or list primes up to n."""
    from preonic.services.math_service import MathService

    obj = get_context(ctx)

    try:
        if list_flag:
            primes = MathService.primes_up_to(number)
            data = {"primes": primes, "count": len(primes), "upper_bound": number}

            if obj.json_mode:
                console.print(json_mod.dumps(data, indent=2))
                return

            console.print(f"[bold cyan]{len(primes)}[/] primes up to [bold]{number}[/]:")
            console.print(", ".join(str(p) for p in primes))
            return

        is_p = MathService.is_prime(number)
        data = {"number": number, "is_prime": is_p}

        if obj.json_mode:
            console.print(json_mod.dumps(data, indent=2))
            return

        if is_p:
            print_success(f"{number} is prime")
        else:
            console.print(f"[bold red]{number}[/] is [bold]not[/] prime")
    except Exception as exc:
        print_error(f"Prime check failed: {exc}")
        raise typer.Exit(code=1) from exc


@app.command()
def factorial(
    ctx: typer.Context,
    number: Annotated[int, typer.Argument(help="Number to compute factorial of.")],
) -> None:
    """Compute the factorial of a number."""
    from preonic.services.math_service import MathService

    obj = get_context(ctx)

    try:
        result = MathService.factorial(number)
    except Exception as exc:
        print_error(f"Factorial failed: {exc}")
        raise typer.Exit(code=1) from exc

    data = {"number": number, "result": result}

    if obj.json_mode:
        console.print(json_mod.dumps(data, indent=2))
        return

    console.print(f"[bold cyan]{number}![/] = [bold]{result}[/]")
    print_success(f"{number}! = {result}")


@app.command()
def gcd(
    ctx: typer.Context,
    a: Annotated[int, typer.Argument(help="First number.")],
    b: Annotated[int, typer.Argument(help="Second number.")],
) -> None:
    """Compute the greatest common divisor of two numbers."""
    from preonic.services.math_service import MathService

    obj = get_context(ctx)

    try:
        result = MathService.gcd(a, b)
    except Exception as exc:
        print_error(f"GCD failed: {exc}")
        raise typer.Exit(code=1) from exc

    data = {"a": a, "b": b, "result": result}

    if obj.json_mode:
        console.print(json_mod.dumps(data, indent=2))
        return

    console.print(f"[bold cyan]gcd({a}, {b})[/] = [bold]{result}[/]")
    print_success(f"gcd({a}, {b}) = {result}")


@app.command()
def lcm(
    ctx: typer.Context,
    a: Annotated[int, typer.Argument(help="First number.")],
    b: Annotated[int, typer.Argument(help="Second number.")],
) -> None:
    """Compute the least common multiple of two numbers."""
    from preonic.services.math_service import MathService

    obj = get_context(ctx)

    try:
        result = MathService.lcm(a, b)
    except Exception as exc:
        print_error(f"LCM failed: {exc}")
        raise typer.Exit(code=1) from exc

    data = {"a": a, "b": b, "result": result}

    if obj.json_mode:
        console.print(json_mod.dumps(data, indent=2))
        return

    console.print(f"[bold cyan]lcm({a}, {b})[/] = [bold]{result}[/]")
    print_success(f"lcm({a}, {b}) = {result}")


@app.command()
def fibonacci(
    ctx: typer.Context,
    count: Annotated[int, typer.Argument(help="Number of Fibonacci numbers to generate.")],
) -> None:
    """Generate the first n Fibonacci numbers."""
    from preonic.services.math_service import MathService

    obj = get_context(ctx)

    try:
        result = MathService.fibonacci(count)
    except Exception as exc:
        print_error(f"Fibonacci failed: {exc}")
        raise typer.Exit(code=1) from exc

    data = {"count": count, "sequence": result}

    if obj.json_mode:
        console.print(json_mod.dumps(data, indent=2))
        return

    console.print(f"[bold cyan]First {count} Fibonacci numbers:[/]")
    console.print(", ".join(str(n) for n in result))
    print_success(f"Generated {count} Fibonacci numbers")


@app.command()
def percentage(
    ctx: typer.Context,
    value: Annotated[float, typer.Argument(help="The part value.")],
    total: Annotated[float, typer.Argument(help="The total value.")],
) -> None:
    """Calculate what percentage value is of total."""
    from preonic.services.math_service import MathService

    obj = get_context(ctx)

    try:
        result = MathService.percentage(value, total)
    except Exception as exc:
        print_error(f"Percentage calculation failed: {exc}")
        raise typer.Exit(code=1) from exc

    data = {"value": value, "total": total, "percentage": result}

    if obj.json_mode:
        console.print(json_mod.dumps(data, indent=2))
        return

    console.print(f"[bold cyan]{value}[/] is [bold]{result}%[/] of [bold]{total}[/]")
    print_success(f"{value} / {total} = {result}%")


@app.command(name="convert-base")
def convert_base(
    ctx: typer.Context,
    value: Annotated[str, typer.Argument(help="Number to convert.")],
    from_base: Annotated[int, typer.Option("--from-base", "-f", help="Source base (2-36).")] = 10,
    to_base: Annotated[int, typer.Option("--to-base", "-t", help="Target base (2-36).")] = 16,
) -> None:
    """Convert a number from one base to another."""
    from preonic.services.math_service import MathService

    obj = get_context(ctx)

    try:
        result = MathService.convert_base(value, from_base, to_base)
    except Exception as exc:
        print_error(f"Base conversion failed: {exc}")
        raise typer.Exit(code=1) from exc

    data = {"input": value, "from_base": from_base, "to_base": to_base, "result": result}

    if obj.json_mode:
        console.print(json_mod.dumps(data, indent=2))
        return

    from rich.table import Table

    table = Table(show_header=False, box=None, padding=(0, 2))
    table.add_column("Property", style="bold cyan")
    table.add_column("Value")
    table.add_row("Input", value)
    table.add_row("From Base", str(from_base))
    table.add_row("To Base", str(to_base))
    table.add_row("Result", result)
    console.print(table)
    print_success(f"Base-{from_base} {value} -> Base-{to_base} {result}")
