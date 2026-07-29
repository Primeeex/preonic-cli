"""HTTP client commands."""

from __future__ import annotations

import json as json_mod
import logging
from typing import Annotated, Any

import typer

from preonic.core.context import get_context
from preonic.formatters.output import console, print_error

app = typer.Typer(
    invoke_without_command=True,
    help="HTTP client for API testing and web requests.",
)

log = logging.getLogger(__name__)


@app.callback(invoke_without_command=True)
def _main(ctx: typer.Context) -> None:
    if ctx.invoked_subcommand is not None:
        return
    console.print("Use [cyan]'preonic http --help'[/] for available commands.")


def _parse_headers(raw: list[str] | None) -> dict[str, str]:
    headers: dict[str, str] = {}
    if not raw:
        return headers
    for item in raw:
        if ":" in item:
            key, _, value = item.partition(":")
            headers[key.strip()] = value.strip()
    return headers


def _parse_auth(raw: str | None) -> tuple[str, str] | None:
    """Parse 'USER:PASS' string into a tuple."""
    if raw is None:
        return None
    if ":" not in raw:
        raise typer.BadParameter("Auth must be in USER:PASS format.")
    user, _, password = raw.partition(":")
    return (user, password)


def _parse_cookies(raw: list[str] | None) -> dict[str, str] | None:
    """Parse repeatable KEY=VALUE strings into a dict."""
    if not raw:
        return None
    cookies: dict[str, str] = {}
    for item in raw:
        if "=" not in item:
            raise typer.BadParameter(f"Cookie must be KEY=VALUE, got: {item!r}")
        key, _, value = item.partition("=")
        cookies[key.strip()] = value.strip()
    return cookies or None


def _display_response(result: dict[str, object]) -> None:
    from rich.panel import Panel
    from rich.syntax import Syntax
    from rich.table import Table

    status_code = int(str(result["status_code"]))
    if 200 <= status_code < 300:
        style = "bold green"
        label = "OK"
    elif 300 <= status_code < 400:
        style = "bold yellow"
        label = "Redirect"
    elif 400 <= status_code < 500:
        style = "bold red"
        label = "Client Error"
    else:
        style = "bold red"
        label = "Server Error"

    url = str(result["url"])
    elapsed = result["elapsed_ms"]
    status_text = str(result["status_text"])

    console.print()
    console.print(
        Panel(
            f"[{style}]{status_code} {status_text}[/] ({label})\n"
            f"[dim]{url}[/]\n"
            f"[dim]Time: {elapsed}ms  |  "
            f"Type: {result['content_type'] or 'unknown'}  |  "
            f"Size: {result['content_length']} bytes[/]",
            title=f"[{style}]Response[/]",
            border_style=style.split()[-1],
        )
    )

    resp_headers = result["headers"]
    if isinstance(resp_headers, dict):
        table = Table(title="Response Headers", box=None, padding=(0, 2))
        table.add_column("Header", style="bold cyan")
        table.add_column("Value")
        for key, val in resp_headers.items():
            table.add_row(str(key), str(val))
        console.print(table)

    body = result.get("body")
    if body:
        console.print()
        if isinstance(body, dict | list):
            formatted = json_mod.dumps(body, indent=2, default=str)
            syntax = Syntax(formatted, "json", theme="monokai", line_numbers=False)
            console.print(Panel(syntax, title="[bold]Body[/]"))
        elif isinstance(body, str) and body.strip():
            is_json = False
            try:
                parsed = json_mod.loads(body)
                formatted = json_mod.dumps(parsed, indent=2, default=str)
                syntax = Syntax(formatted, "json", theme="monokai", line_numbers=False)
                console.print(Panel(syntax, title="[bold]Body[/]"))
                is_json = True
            except (json_mod.JSONDecodeError, ValueError):
                pass
            if not is_json:
                console.print(Panel(body, title="[bold]Body[/]"))
        elif isinstance(body, bytes):
            console.print(Panel(f"[dim]{len(body)} bytes[/]", title="[bold]Body (binary)[/]"))

    console.print()


def _json_output(result: dict[str, object]) -> None:
    serializable: dict[str, Any] = {}
    for key, value in result.items():
        if isinstance(value, bytes):
            serializable[key] = f"<{len(value)} bytes>"
        else:
            serializable[key] = value
    console.print(json_mod.dumps(serializable, indent=2, default=str))


@app.command()
def get(
    ctx: typer.Context,
    url: Annotated[str, typer.Argument(help="URL to request.")],
    header: Annotated[
        list[str] | None,
        typer.Option("--header", "-H", help="Header in KEY:VALUE format (repeatable)."),
    ] = None,
    timeout: Annotated[
        int, typer.Option("--timeout", "-t", help="Request timeout in seconds.")
    ] = 30,
    save: Annotated[
        str | None, typer.Option("--save", "-s", help="Save response body to file.")
    ] = None,
    verbose: Annotated[bool, typer.Option("--verbose", "-V", help="Show verbose output.")] = False,
    json_output_flag: Annotated[bool, typer.Option("--json", "-j", help="Output as JSON.")] = False,
    auth: Annotated[
        str | None, typer.Option("--auth", "-a", help="Basic auth in USER:PASS format.")
    ] = None,
    cookie: Annotated[
        list[str] | None,
        typer.Option("--cookie", "-b", help="Cookie KEY=VALUE (repeatable)."),
    ] = None,
    retry: Annotated[int, typer.Option("--retry", "-r", help="Number of retries on failure.")] = 0,
    proxy_url: Annotated[
        str | None, typer.Option("--proxy", help="Proxy URL (http://host:port).")
    ] = None,
    insecure: Annotated[
        bool, typer.Option("--insecure", "-k", help="Skip TLS certificate verification.")
    ] = False,
) -> None:
    """Send an HTTP GET request."""
    from preonic.services.http_service import HttpService

    obj = get_context(ctx)

    headers = _parse_headers(header)
    parsed_auth = _parse_auth(auth)
    parsed_cookies = _parse_cookies(cookie)

    if insecure:
        console.print("[bold yellow]Warning:[/] TLS verification is disabled.")

    max_attempts = max(retry + 1, 1)
    last_exc: Exception | None = None
    result: dict[str, Any] = {}

    for attempt in range(1, max_attempts + 1):
        try:
            result = HttpService.get(
                url,
                headers=headers or None,
                timeout=timeout,
                save_to=save,
                auth=parsed_auth,
                cookies=parsed_cookies,
                proxy_url=proxy_url,
                verify_tls=not insecure,
            )
            last_exc = None
            break
        except Exception as exc:
            last_exc = exc
            if attempt < max_attempts:
                log.debug("Attempt %d/%d failed: %s — retrying...", attempt, max_attempts, exc)
                console.print(f"[dim]Attempt {attempt}/{max_attempts} failed, retrying...[/]")
            continue

    if last_exc is not None:
        print_error(str(last_exc))
        raise typer.Exit(code=1) from last_exc

    if obj.json_mode or json_output_flag:
        _json_output(result)
        return

    _display_response(result)


@app.command()
def post(
    ctx: typer.Context,
    url: Annotated[str, typer.Argument(help="URL to request.")],
    data: Annotated[str | None, typer.Option("--data", "-d", help="Request body data.")] = None,
    header: Annotated[
        list[str] | None,
        typer.Option("--header", "-H", help="Header in KEY:VALUE format (repeatable)."),
    ] = None,
    timeout: Annotated[
        int, typer.Option("--timeout", "-t", help="Request timeout in seconds.")
    ] = 30,
    json_body: Annotated[bool, typer.Option("--json-body", help="Parse --data as JSON.")] = False,
    json_output_flag: Annotated[bool, typer.Option("--json", "-j", help="Output as JSON.")] = False,
    auth: Annotated[
        str | None, typer.Option("--auth", "-a", help="Basic auth in USER:PASS format.")
    ] = None,
    cookie: Annotated[
        list[str] | None,
        typer.Option("--cookie", "-b", help="Cookie KEY=VALUE (repeatable)."),
    ] = None,
    proxy_url: Annotated[
        str | None, typer.Option("--proxy", help="Proxy URL (http://host:port).")
    ] = None,
    insecure: Annotated[
        bool, typer.Option("--insecure", "-k", help="Skip TLS certificate verification.")
    ] = False,
) -> None:
    """Send an HTTP POST request."""
    from preonic.services.http_service import HttpService

    obj = get_context(ctx)

    headers = _parse_headers(header)
    parsed_auth = _parse_auth(auth)
    parsed_cookies = _parse_cookies(cookie)

    body = data
    if body and json_body and "Content-Type" not in headers:
        headers["Content-Type"] = "application/json"

    if insecure:
        console.print("[bold yellow]Warning:[/] TLS verification is disabled.")

    try:
        result = HttpService.post(
            url,
            headers=headers or None,
            body=body,
            timeout=timeout,
            auth=parsed_auth,
            cookies=parsed_cookies,
            proxy_url=proxy_url,
            verify_tls=not insecure,
        )
    except Exception as exc:
        print_error(str(exc))
        raise typer.Exit(code=1) from exc

    if obj.json_mode or json_output_flag:
        _json_output(result)
        return

    _display_response(result)


@app.command()
def put(
    ctx: typer.Context,
    url: Annotated[str, typer.Argument(help="URL to request.")],
    data: Annotated[str | None, typer.Option("--data", "-d", help="Request body data.")] = None,
    header: Annotated[
        list[str] | None,
        typer.Option("--header", "-H", help="Header in KEY:VALUE format (repeatable)."),
    ] = None,
    timeout: Annotated[
        int, typer.Option("--timeout", "-t", help="Request timeout in seconds.")
    ] = 30,
    json_body: Annotated[bool, typer.Option("--json-body", help="Parse --data as JSON.")] = False,
    json_output_flag: Annotated[bool, typer.Option("--json", "-j", help="Output as JSON.")] = False,
    auth: Annotated[
        str | None, typer.Option("--auth", "-a", help="Basic auth in USER:PASS format.")
    ] = None,
    cookie: Annotated[
        list[str] | None,
        typer.Option("--cookie", "-b", help="Cookie KEY=VALUE (repeatable)."),
    ] = None,
    proxy_url: Annotated[
        str | None, typer.Option("--proxy", help="Proxy URL (http://host:port).")
    ] = None,
    insecure: Annotated[
        bool, typer.Option("--insecure", "-k", help="Skip TLS certificate verification.")
    ] = False,
) -> None:
    """Send an HTTP PUT request."""
    from preonic.services.http_service import HttpService

    obj = get_context(ctx)

    headers = _parse_headers(header)
    parsed_auth = _parse_auth(auth)
    parsed_cookies = _parse_cookies(cookie)

    body = data
    if body and json_body and "Content-Type" not in headers:
        headers["Content-Type"] = "application/json"

    if insecure:
        console.print("[bold yellow]Warning:[/] TLS verification is disabled.")

    try:
        result = HttpService.put(
            url,
            headers=headers or None,
            body=body,
            timeout=timeout,
            auth=parsed_auth,
            cookies=parsed_cookies,
            proxy_url=proxy_url,
            verify_tls=not insecure,
        )
    except Exception as exc:
        print_error(str(exc))
        raise typer.Exit(code=1) from exc

    if obj.json_mode or json_output_flag:
        _json_output(result)
        return

    _display_response(result)


@app.command()
def delete(
    ctx: typer.Context,
    url: Annotated[str, typer.Argument(help="URL to request.")],
    header: Annotated[
        list[str] | None,
        typer.Option("--header", "-H", help="Header in KEY:VALUE format (repeatable)."),
    ] = None,
    timeout: Annotated[
        int, typer.Option("--timeout", "-t", help="Request timeout in seconds.")
    ] = 30,
    json_output_flag: Annotated[bool, typer.Option("--json", "-j", help="Output as JSON.")] = False,
    auth: Annotated[
        str | None, typer.Option("--auth", "-a", help="Basic auth in USER:PASS format.")
    ] = None,
    cookie: Annotated[
        list[str] | None,
        typer.Option("--cookie", "-b", help="Cookie KEY=VALUE (repeatable)."),
    ] = None,
    proxy_url: Annotated[
        str | None, typer.Option("--proxy", help="Proxy URL (http://host:port).")
    ] = None,
    insecure: Annotated[
        bool, typer.Option("--insecure", "-k", help="Skip TLS certificate verification.")
    ] = False,
) -> None:
    """Send an HTTP DELETE request."""
    from preonic.services.http_service import HttpService

    obj = get_context(ctx)

    headers = _parse_headers(header)
    parsed_auth = _parse_auth(auth)
    parsed_cookies = _parse_cookies(cookie)

    if insecure:
        console.print("[bold yellow]Warning:[/] TLS verification is disabled.")

    try:
        result = HttpService.delete(
            url,
            headers=headers or None,
            timeout=timeout,
            auth=parsed_auth,
            cookies=parsed_cookies,
            proxy_url=proxy_url,
            verify_tls=not insecure,
        )
    except Exception as exc:
        print_error(str(exc))
        raise typer.Exit(code=1) from exc

    if obj.json_mode or json_output_flag:
        _json_output(result)
        return

    _display_response(result)


@app.command()
def head(
    ctx: typer.Context,
    url: Annotated[str, typer.Argument(help="URL to request.")],
    header: Annotated[
        list[str] | None,
        typer.Option("--header", "-H", help="Header in KEY:VALUE format (repeatable)."),
    ] = None,
    timeout: Annotated[
        int, typer.Option("--timeout", "-t", help="Request timeout in seconds.")
    ] = 30,
    json_output_flag: Annotated[bool, typer.Option("--json", "-j", help="Output as JSON.")] = False,
    auth: Annotated[
        str | None, typer.Option("--auth", "-a", help="Basic auth in USER:PASS format.")
    ] = None,
    cookie: Annotated[
        list[str] | None,
        typer.Option("--cookie", "-b", help="Cookie KEY=VALUE (repeatable)."),
    ] = None,
    proxy_url: Annotated[
        str | None, typer.Option("--proxy", help="Proxy URL (http://host:port).")
    ] = None,
    insecure: Annotated[
        bool, typer.Option("--insecure", "-k", help="Skip TLS certificate verification.")
    ] = False,
) -> None:
    """Send an HTTP HEAD request."""
    from preonic.services.http_service import HttpService

    obj = get_context(ctx)

    headers = _parse_headers(header)
    parsed_auth = _parse_auth(auth)
    parsed_cookies = _parse_cookies(cookie)

    if insecure:
        console.print("[bold yellow]Warning:[/] TLS verification is disabled.")

    try:
        result = HttpService.head(
            url,
            headers=headers or None,
            timeout=timeout,
            auth=parsed_auth,
            cookies=parsed_cookies,
            proxy_url=proxy_url,
            verify_tls=not insecure,
        )
    except Exception as exc:
        print_error(str(exc))
        raise typer.Exit(code=1) from exc

    if obj.json_mode or json_output_flag:
        _json_output(result)
        return

    _display_response(result)
