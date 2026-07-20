"""Developer utility commands."""

from __future__ import annotations

import json as json_mod
from pathlib import Path
from typing import Annotated

import typer

from preonic.core.context import get_context
from preonic.formatters.output import console, print_error, print_success

app = typer.Typer(
    invoke_without_command=True,
    help="Developer utilities: UUID, hash, base64, timestamp, regex, gitignore.",
)


@app.callback(invoke_without_command=True)
def _main(ctx: typer.Context) -> None:
    if ctx.invoked_subcommand is not None:
        return
    console.print("[bold]preonic dev[/] — Use [cyan]preonic dev --help[/] for subcommands.")


@app.command()
def uuid(
    ctx: typer.Context,
    version: Annotated[int, typer.Option("--version", "-v", help="UUID version: 1 or 4.")] = 4,
    count: Annotated[int, typer.Option("--count", "-n", help="Number of UUIDs to generate.")] = 1,
) -> None:
    """Generate UUIDs."""
    from preonic.services.developer import DeveloperService

    obj = get_context(ctx)
    try:
        uuids = DeveloperService.generate_uuid(version=version, count=count)
    except Exception as exc:
        print_error(str(exc))
        raise typer.Exit(code=1) from exc

    if obj.json_mode:
        console.print(json_mod.dumps({"uuids": uuids}, indent=2))
    else:
        for u in uuids:
            console.print(f"  [bold cyan]{u}[/]")


@app.command(name="hash")
def hash_cmd(
    ctx: typer.Context,
    data: Annotated[str | None, typer.Argument(help="String to hash.")] = None,
    algorithm: Annotated[str, typer.Option("--algorithm", "-a", help="Hash algorithm.")] = "sha256",
    file: Annotated[str | None, typer.Option("--file", "-f", help="File to hash.")] = None,
    list_algos: Annotated[
        bool, typer.Option("--list", "-l", help="List available algorithms.")
    ] = False,
) -> None:
    """Hash data or files."""
    from preonic.services.developer import DeveloperService

    obj = get_context(ctx)

    if list_algos:
        algos = DeveloperService.available_algorithms()
        if obj.json_mode:
            console.print(json_mod.dumps({"algorithms": algos}, indent=2))
        else:
            console.print("[bold cyan]Available algorithms:[/]")
            for a in algos:
                console.print(f"  {a}")
        return

    if data is None and file is None:
        print_error("Provide data or --file")
        raise typer.Exit(code=1)

    try:
        result = DeveloperService.hash_data(data or "", algorithm=algorithm, file=file)
    except Exception as exc:
        print_error(str(exc))
        raise typer.Exit(code=1) from exc

    if obj.json_mode:
        console.print(
            json_mod.dumps(
                {
                    "algorithm": algorithm,
                    "hash": result,
                    "file": file,
                },
                indent=2,
            )
        )
    else:
        console.print(f"  [bold cyan]{algorithm}:[/] {result}")


@app.command()
def base64(
    ctx: typer.Context,
    data: Annotated[str | None, typer.Argument(help="String to encode/decode.")] = None,
    decode: Annotated[
        bool, typer.Option("--decode", "-d", help="Decode instead of encode.")
    ] = False,
    file: Annotated[str | None, typer.Option("--file", "-f", help="File to encode.")] = None,
) -> None:
    """Base64 encode or decode."""
    from preonic.services.developer import DeveloperService

    obj = get_context(ctx)

    try:
        if decode:
            input_data = data or ""
            if not input_data and file:
                input_data = data or Path(file).read_text(encoding="utf-8").strip()
            result = DeveloperService.base64_decode(input_data)
        else:
            result = DeveloperService.base64_encode(data or "", file=file)
    except Exception as exc:
        print_error(str(exc))
        raise typer.Exit(code=1) from exc

    if obj.json_mode:
        console.print(
            json_mod.dumps(
                {
                    "operation": "decode" if decode else "encode",
                    "result": result,
                },
                indent=2,
            )
        )
    else:
        console.print(result)


@app.command()
def timestamp(
    ctx: typer.Context,
    value: Annotated[str, typer.Argument(help="Unix timestamp or ISO 8601 date.")],
) -> None:
    """Convert between timestamp formats."""
    from preonic.services.developer import DeveloperService

    obj = get_context(ctx)
    try:
        result = DeveloperService.timestamp_convert(value)
    except Exception as exc:
        print_error(str(exc))
        raise typer.Exit(code=1) from exc

    if obj.json_mode:
        console.print(json_mod.dumps(result, indent=2))
    else:
        from rich.table import Table

        table = Table(show_header=False, box=None, padding=(0, 2))
        table.add_column("Format", style="bold cyan")
        table.add_column("Value")
        table.add_row("Unix (seconds)", str(result.get("unix", "")))
        table.add_row("Unix (ms)", str(result.get("unix_ms", "")))
        table.add_row("ISO 8601", str(result.get("iso", "")))
        table.add_row("Date", str(result.get("date", "")))
        table.add_row("Time", str(result.get("time", "")))
        table.add_row("Human", str(result.get("human", "")))
        console.print(table)


@app.command()
def regex(
    ctx: typer.Context,
    pattern: Annotated[str, typer.Argument(help="Regex pattern.")],
    test: Annotated[
        str | None, typer.Option("--test", "-t", help="Test string to match against.")
    ] = None,
) -> None:
    """Test a regex pattern."""
    from preonic.services.developer import DeveloperService

    obj = get_context(ctx)

    if not test:
        import sys

        if not sys.stdin.isatty():
            test = sys.stdin.read()
        else:
            print_error("Provide --test or pipe input")
            raise typer.Exit(code=1)

    result = DeveloperService.regex_test(pattern, test)

    if obj.json_mode:
        console.print(json_mod.dumps(result, indent=2))
    elif result["valid"]:
        print_success("Pattern is valid")
        if result["match_count"] > 0:
            console.print(f"  Found [bold]{result['match_count']}[/] match(es)")
            if result.get("matches"):
                for m in result["matches"][:20]:
                    console.print(f"  [green]{m}[/]")
        else:
            console.print("  [yellow]No matches found[/]")
        if result.get("full_match"):
            console.print("  Pattern fully matches the input")
    else:
        print_error(f"Invalid regex: {result.get('error')}")
        raise typer.Exit(code=1)


@app.command()
def gitignore(
    ctx: typer.Context,
    template: Annotated[
        str, typer.Argument(help="Gitignore template: python, node, go, rust, java.")
    ],
    output: Annotated[str | None, typer.Option("--output", "-o", help="Output file path.")] = None,
) -> None:
    """Generate a .gitignore file from a template."""
    from preonic.services.developer import DeveloperService

    obj = get_context(ctx)
    content = DeveloperService.gitignore_template(template)

    if content is None:
        available = ", ".join(DeveloperService.available_gitignore_templates())
        print_error(f"Unknown template: {template}. Available: {available}")
        raise typer.Exit(code=1)

    if output:
        Path(output).write_text(content, encoding="utf-8")
        print_success(f"Created {output}")
    else:
        if obj.json_mode:
            console.print(json_mod.dumps({"template": template, "content": content}, indent=2))
        else:
            console.print(content)


@app.command()
def env(
    ctx: typer.Context,
    name: Annotated[str | None, typer.Argument(help="Environment variable name.")] = None,
    sort: Annotated[bool, typer.Option("--sort", "-s", help="Sort variables.")] = False,
) -> None:
    """Show environment variables."""
    import os

    obj = get_context(ctx)

    if name:
        value = os.environ.get(name)
        if obj.json_mode:
            console.print(json_mod.dumps({name: value}, indent=2))
        elif value is not None:
            console.print(f"[bold cyan]{name}={value}[/]")
        else:
            print_error(f"Environment variable not set: {name}")
            raise typer.Exit(code=1)
    else:
        env_items = sorted(os.environ.items()) if sort else list(os.environ.items())

        if obj.json_mode:
            console.print(json_mod.dumps(dict(env_items), indent=2, default=str))
        else:
            from rich.table import Table

            table = Table(show_header=True, header_style="bold cyan")
            table.add_column("Variable")
            table.add_column("Value")
            for key, val in env_items[:100]:
                table.add_row(key, val[:120] + ("..." if len(val) > 120 else ""))
            console.print(table)
            if len(env_items) > 100:
                console.print(f"[dim]Showing 100 of {len(env_items)} variables[/]")
