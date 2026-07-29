"""Developer utility commands."""

from __future__ import annotations

import json as json_mod
from pathlib import Path
from typing import Annotated

import typer

from preonic.core.context import get_context
from preonic.formatters.output import console, print_error, print_success, print_warning

app = typer.Typer(
    invoke_without_command=True,
    help="Developer utilities: UUID, hash, base64, timestamp, regex, gitignore, benchmark, port-check, dependency-tree, changelog.",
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


@app.command(name="regex-test")
def regex_test(
    ctx: typer.Context,
    pattern: Annotated[str, typer.Argument(help="Regex pattern.")],
    test_string: Annotated[str, typer.Argument(help="String to test against.")],
    all_matches: Annotated[
        bool, typer.Option("--all-matches", "-a", help="Show all matches, not just first.")
    ] = False,
) -> None:
    """Test a regex pattern against a string."""
    import re

    obj = get_context(ctx)

    try:
        compiled = re.compile(pattern)
    except re.error as exc:
        print_error(f"Invalid regex: {exc}")
        raise typer.Exit(code=1) from exc

    matches: list[dict[str, object]] = []

    if all_matches:
        for hit in compiled.finditer(test_string):
            entry: dict[str, object] = {
                "match": hit.group(),
                "start": hit.start(),
                "end": hit.end(),
            }
            if hit.groups():
                entry["groups"] = list(hit.groups())
            if compiled.groupindex:
                entry["named_groups"] = dict(hit.groupdict())
            matches.append(entry)
    else:
        single = compiled.search(test_string)
        if single:
            entry = {
                "match": single.group(),
                "start": single.start(),
                "end": single.end(),
            }
            if single.groups():
                entry["groups"] = list(single.groups())
            if compiled.groupindex:
                entry["named_groups"] = dict(single.groupdict())
            matches.append(entry)

    result: dict[str, object] = {
        "pattern": pattern,
        "test_string": test_string,
        "valid": True,
        "match_count": len(matches),
        "matches": matches,
    }

    if obj.json_mode:
        console.print(json_mod.dumps(result, indent=2))
    elif matches:
        print_success(f"Found [bold]{len(matches)}[/] match(es)")
        for m_entry in matches:
            span = f"[{m_entry['start']}:{m_entry['end']}]"
            console.print(f"  [green]{m_entry['match']}[/]  [dim]{span}[/]")
            if "groups" in m_entry:
                console.print(f"    groups: {m_entry['groups']}")
            if "named_groups" in m_entry:
                console.print(f"    named: {m_entry['named_groups']}")
    else:
        console.print("  [yellow]No matches found[/]")


@app.command()
def benchmark(
    ctx: typer.Context,
    code: Annotated[str, typer.Argument(help="Python code to benchmark.")],
    iterations: Annotated[
        int, typer.Option("--iterations", "-n", help="Number of iterations.")
    ] = 100,
) -> None:
    """Micro-benchmark a Python code snippet."""
    import statistics
    import timeit

    obj = get_context(ctx)

    try:
        times = timeit.repeat(code, repeat=5, number=iterations)
    except Exception as exc:
        print_error(f"Execution failed: {exc}")
        raise typer.Exit(code=1) from exc

    all_times = [t / iterations for t in times]

    result: dict[str, object] = {
        "code": code,
        "iterations": iterations,
        "repeats": len(times),
        "min_s": round(min(all_times), 8),
        "max_s": round(max(all_times), 8),
        "mean_s": round(statistics.mean(all_times), 8),
        "median_s": round(statistics.median(all_times), 8),
    }

    if obj.json_mode:
        console.print(json_mod.dumps(result, indent=2))
    else:
        from rich.table import Table

        table = Table(show_header=False, box=None, padding=(0, 2))
        table.add_column("Metric", style="bold cyan")
        table.add_column("Value")
        table.add_row("Code", code)
        table.add_row("Iterations", str(iterations))
        table.add_row("Repeats", str(len(times)))
        table.add_row("Min", f"{min(all_times):.8f}s")
        table.add_row("Max", f"{max(all_times):.8f}s")
        table.add_row("Mean", f"{statistics.mean(all_times):.8f}s")
        table.add_row("Median", f"{statistics.median(all_times):.8f}s")
        console.print(table)


@app.command(name="port-check")
def port_check(
    ctx: typer.Context,
    port: Annotated[int, typer.Argument(help="Port number to check.")],
    host: Annotated[str, typer.Option("--host", help="Host to check.")] = "127.0.0.1",
    timeout: Annotated[float, typer.Option("--timeout", "-t", help="Timeout in seconds.")] = 3.0,
) -> None:
    """Check if a port is open on a host."""
    import socket

    obj = get_context(ctx)

    open_port = False
    error_msg: str | None = None
    try:
        with socket.create_connection((host, port), timeout=timeout):
            open_port = True
    except OSError as exc:
        error_msg = str(exc)

    result: dict[str, object] = {
        "host": host,
        "port": port,
        "open": open_port,
        "error": error_msg,
    }

    if obj.json_mode:
        console.print(json_mod.dumps(result, indent=2))
    elif open_port:
        print_success(f"[bold]{host}:{port}[/] is open")
    else:
        detail = f" ({error_msg})" if error_msg else ""
        print_error(f"[bold]{host}:{port}[/] is closed or unreachable{detail}")


@app.command(name="dependency-tree")
def dependency_tree(
    ctx: typer.Context,
    package: Annotated[str | None, typer.Option("--package", "-p", help="Package name.")] = None,
) -> None:
    """Show Python package dependency tree."""
    from importlib.metadata import packages_distributions

    from rich.tree import Tree

    obj = get_context(ctx)

    dist_map = packages_distributions()
    installed = sorted(dist_map.keys())

    if not installed:
        print_warning("No installed packages found.")
        return

    def _collect_deps(dist_name: str, tree: Tree, seen: set[str]) -> None:
        try:
            from importlib.metadata import requires as get_requires

            reqs = get_requires(dist_name)
        except Exception:
            return
        if reqs is None:
            return
        for req in reqs:
            dep_name = (
                req.split(";")[0]
                .split("[")[0]
                .split(">")[0]
                .split("<")[0]
                .split("=")[0]
                .split("!")[0]
                .strip()
            )
            if not dep_name or dep_name in seen:
                continue
            seen.add(dep_name)
            branch = tree.add(f"[cyan]{dep_name}[/]")
            if dep_name in dist_map:
                _collect_deps(dep_name, branch, seen)

    if package:
        target = package
        if target not in dist_map:
            print_error(f"Package not found: {target}")
            raise typer.Exit(code=1)
        tree = Tree(f"[bold]{target}[/]")
        _collect_deps(target, tree, {target})
    else:
        tree = Tree("[bold]Installed Packages[/]")
        for name in installed[:200]:
            branch = tree.add(f"[cyan]{name}[/]")
            _collect_deps(name, branch, {name})

    if obj.json_mode:

        def _tree_to_dict(name: str, seen: set[str]) -> dict[str, object]:
            deps: dict[str, object] = {}
            try:
                from importlib.metadata import requires as get_requires

                reqs = get_requires(name)
            except Exception:
                return deps
            if reqs is None:
                return deps
            for req in reqs:
                dep_name = (
                    req.split(";")[0]
                    .split("[")[0]
                    .split(">")[0]
                    .split("<")[0]
                    .split("=")[0]
                    .split("!")[0]
                    .strip()
                )
                if not dep_name or dep_name in seen:
                    continue
                seen.add(dep_name)
                if dep_name in dist_map:
                    deps[dep_name] = _tree_to_dict(dep_name, seen.copy())
                else:
                    deps[dep_name] = {}
            return deps

        if package:
            console.print(json_mod.dumps({package: _tree_to_dict(package, {package})}, indent=2))
        else:
            out = {}
            for name in installed[:200]:
                out[name] = _tree_to_dict(name, {name})
            console.print(json_mod.dumps(out, indent=2))
    else:
        console.print(tree)


@app.command()
def changelog(
    ctx: typer.Context,
    count: Annotated[int, typer.Option("--count", "-n", help="Number of commits to show.")] = 20,
) -> None:
    """Show recent git commits with conventional commit parsing."""
    import subprocess

    obj = get_context(ctx)

    try:
        result_proc = subprocess.run(
            [
                "git",
                "log",
                f"-{count}",
                "--pretty=format:%H|%s|%an|%ai",
                "--no-decorate",
            ],
            capture_output=True,
            text=True,
            check=True,
        )
    except FileNotFoundError:
        print_error("git is not installed or not in PATH")
        raise typer.Exit(code=1) from None
    except subprocess.CalledProcessError as exc:
        print_error(f"git log failed: {exc.stderr.strip()}")
        raise typer.Exit(code=1) from exc

    raw_lines = result_proc.stdout.strip().split("\n") if result_proc.stdout.strip() else []

    import re as re_mod

    conventional_re = re_mod.compile(
        r"^(?P<type>\w+)"
        r"(?:\((?P<scope>[^)]*)\))?"
        r"(?P<breaking>!)?"
        r": (?P<description>.+)$"
    )

    entries: list[dict[str, object]] = []
    for line in raw_lines:
        parts = line.split("|", 3)
        if len(parts) < 4:
            continue
        sha, subject, author, date = parts
        entry: dict[str, object] = {
            "sha": sha[:12],
            "subject": subject,
            "author": author,
            "date": date.strip(),
        }
        conv = conventional_re.match(subject)
        if conv:
            entry["type"] = conv.group("type")
            if conv.group("scope"):
                entry["scope"] = conv.group("scope")
            if conv.group("breaking"):
                entry["breaking"] = True
            entry["description"] = conv.group("description")
        entries.append(entry)

    if obj.json_mode:
        console.print(json_mod.dumps(entries, indent=2))
    else:
        from rich.table import Table

        table = Table(show_header=True, header_style="bold cyan")
        table.add_column("SHA", style="dim")
        table.add_column("Type", style="bold")
        table.add_column("Description")
        table.add_column("Author")
        table.add_column("Date", style="dim")

        for e in entries:
            e_sha = str(e["sha"])
            e_subject = str(e["subject"])
            e_author = str(e["author"])
            e_date = str(e["date"])
            ctype = str(e.get("type", "")) if "type" in e else ""
            desc = str(e.get("description", e_subject))
            if "scope" in e:
                desc = f"({e['scope']}) {desc}"
            breaking = " [red]BREAKING[/]" if e.get("breaking") else ""
            table.add_row(e_sha, ctype, desc + breaking, e_author, e_date)

        console.print(table)
