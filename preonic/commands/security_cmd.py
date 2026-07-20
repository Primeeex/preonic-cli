"""Security commands — entropy, hash, token, encrypt, decrypt, audit, permissions."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Annotated

import typer

from preonic.core.context import get_context
from preonic.exceptions import CommandError
from preonic.formatters.output import console, print_error, print_info, print_success

app = typer.Typer(
    invoke_without_command=True,
    help="Security tools: entropy, hashing, tokens, encryption, audit.",
)


@app.callback(invoke_without_command=True)
def _main(ctx: typer.Context) -> None:
    if ctx.invoked_subcommand is not None:
        return
    console.print("Use [cyan]'preonic security --help'[/] for available commands.")


@app.command()
def entropy(
    ctx: typer.Context,
    password: Annotated[str, typer.Argument(help="Password or passphrase to analyze.")],
) -> None:
    """Calculate password entropy and strength rating."""
    from preonic.services.security_service import SecurityService

    obj = get_context(ctx)

    try:
        result = SecurityService.calculate_entropy(password)
    except CommandError as exc:
        print_error(str(exc))
        raise typer.Exit(code=1) from exc

    if obj.json_mode:
        console.print(json.dumps(result, indent=2, default=str))
        return

    from rich.table import Table

    table = Table(show_header=False, box=None, padding=(0, 2))
    table.add_column("Property", style="bold cyan")
    table.add_column("Value")

    table.add_row("Entropy", f"{result['entropy_bits']} bits")
    table.add_row("Strength", result["strength"])
    table.add_row("Rating", f"{'*' * result['rating']} ({result['rating']}/5)")

    crack_time = result["crack_time_seconds"]
    if crack_time < 60:
        time_str = f"{crack_time} seconds"
    elif crack_time < 3600:
        time_str = f"{crack_time / 60:.1f} minutes"
    elif crack_time < 86400:
        time_str = f"{crack_time / 3600:.1f} hours"
    elif crack_time < 31536000:
        time_str = f"{crack_time / 86400:.1f} days"
    else:
        time_str = f"{crack_time / 31536000:.1f} years"
    table.add_row("Est. Crack Time", time_str)

    if result["is_common"]:
        table.add_row("Warning", "[red]This is a commonly used password![/]")

    console.print(table)

    if result["recommendations"]:
        print_info("Recommendations:")
        for rec in result["recommendations"]:
            console.print(f"  • {rec}")


@app.command(name="hash")
def hash_command(
    ctx: typer.Context,
    data: Annotated[str | None, typer.Argument(help="Data to hash.")] = None,
    algorithm: Annotated[str, typer.Option("--algorithm", "-a", help="Hash algorithm.")] = "sha256",
    file: Annotated[
        str | None, typer.Option("--file", "-f", help="Hash a file instead of text.")
    ] = None,
    verify: Annotated[
        str | None, typer.Option("--verify", help="Verify hash against expected value.")
    ] = None,
) -> None:
    """Hash data or files using various algorithms."""
    from preonic.services.security_service import SecurityService

    obj = get_context(ctx)

    if not data and not file:
        print_error("Provide data to hash or use --file.")
        raise typer.Exit(code=1)

    try:
        if verify:
            result = SecurityService.verify_hash(
                data or "", verify, algorithm, file=Path(file) if file else None
            )
        else:
            result = SecurityService.hash_data(
                data or "", algorithm, file=Path(file) if file else None
            )
    except CommandError as exc:
        print_error(str(exc))
        raise typer.Exit(code=1) from exc

    if obj.json_mode:
        console.print(json.dumps(result, indent=2, default=str))
        return

    if verify:
        if result["match"]:
            print_success("Hash matches!")
        else:
            print_error("Hash does NOT match!")
        console.print(f"  Expected: {result['expected']}")
        console.print(f"  Computed: {result['computed']}")
    else:
        print_success(f"{result['algorithm'].upper()} hash:")
        console.print(f"  {result['hexdigest']}")


@app.command()
def token(
    ctx: typer.Context,
    length: Annotated[int, typer.Option("--length", "-l", help="Token length.")] = 32,
    token_type: Annotated[
        str, typer.Option("--type", "-t", help="Token type: hex, urlsafe, random.")
    ] = "hex",
    count: Annotated[int, typer.Option("--count", "-n", help="Number of tokens to generate.")] = 1,
) -> None:
    """Generate secure random tokens."""
    from preonic.services.security_service import SecurityService

    obj = get_context(ctx)

    try:
        tokens = [SecurityService.generate_token(length, token_type) for _ in range(count)]
    except CommandError as exc:
        print_error(str(exc))
        raise typer.Exit(code=1) from exc

    if obj.json_mode:
        console.print(
            json.dumps({"tokens": tokens, "type": token_type, "length": length}, indent=2)
        )
        return

    for t in tokens:
        print_success(t)


@app.command()
def encrypt(
    ctx: typer.Context,
    data: Annotated[str | None, typer.Argument(help="Text to encrypt.")] = None,
    key: Annotated[str | None, typer.Option("--key", "-k", help="Encryption key.")] = None,
    file: Annotated[
        str | None, typer.Option("--file", "-f", help="Encrypt a file instead of text.")
    ] = None,
    generate_key: Annotated[
        bool, typer.Option("--generate-key", help="Generate a new encryption key.")
    ] = False,
) -> None:
    """Encrypt text or files using Fernet authenticated encryption."""
    from preonic.services.encryption_service import EncryptionService

    obj = get_context(ctx)

    if generate_key:
        result = EncryptionService.generate_key()
        if obj.json_mode:
            console.print(json.dumps(result, indent=2))
        else:
            print_info("Generated encryption key (save this — it cannot be recovered):")
            console.print(f"  [bold]{result['key']}[/]")
        return

    if not key:
        print_error("Provide --key or use --generate-key.")
        raise typer.Exit(code=1)

    try:
        if file:
            result = EncryptionService.encrypt_file(Path(file), key)
        elif data:
            result = EncryptionService.encrypt_text(data, key)
        else:
            print_error("Provide text data or --file.")
            raise typer.Exit(code=1)
    except CommandError as exc:
        print_error(str(exc))
        raise typer.Exit(code=1) from exc

    if obj.json_mode:
        console.print(json.dumps(result, indent=2, default=str))
        return

    if file:
        print_success(f"File encrypted: {result['encrypted']}")
    else:
        console.print(result["encrypted"])


@app.command()
def decrypt(
    ctx: typer.Context,
    key: Annotated[
        str, typer.Option("--key", "-k", help="Decryption key.", prompt=True, hide_input=True)
    ],
    data: Annotated[str | None, typer.Argument(help="Encrypted text to decrypt.")] = None,
    file: Annotated[
        str | None, typer.Option("--file", "-f", help="Decrypt a file instead of text.")
    ] = None,
) -> None:
    """Decrypt text or files using Fernet authenticated encryption."""
    from preonic.services.encryption_service import EncryptionService

    obj = get_context(ctx)

    try:
        if file:
            result = EncryptionService.decrypt_file(Path(file), key)
        elif data:
            result = EncryptionService.decrypt_text(data, key)
        else:
            print_error("Provide encrypted text or --file.")
            raise typer.Exit(code=1)
    except CommandError as exc:
        print_error(str(exc))
        raise typer.Exit(code=1) from exc

    if obj.json_mode:
        console.print(json.dumps(result, indent=2, default=str))
        return

    if file:
        print_success(f"File decrypted: {result['decrypted']}")
    else:
        console.print(result["decrypted"])


@app.command()
def audit(
    ctx: typer.Context,
    path: Annotated[str, typer.Argument(help="Directory to audit.")] = ".",
    recursive: Annotated[
        bool, typer.Option("--recursive", "-r", help="Scan directories recursively.")
    ] = False,
    check_secrets: Annotated[
        bool, typer.Option("--secrets", help="Check for exposed secrets.")
    ] = False,
) -> None:
    """Audit files for dangerous permissions and security risks."""
    from preonic.services.audit_service import AuditService

    obj = get_context(ctx)
    scan_path = Path(path)

    if not scan_path.exists():
        print_error(f"Path not found: {scan_path}")
        raise typer.Exit(code=1)

    results = AuditService.scan_dangerous_permissions(
        [scan_path],
        recursive=recursive,
    )

    if check_secrets:
        secrets = AuditService.check_exposed_secrets(scan_path)
        if secrets:
            results.extend(secrets)

    if obj.json_mode:
        console.print(json.dumps(results, indent=2, default=str))
        return

    if not results:
        print_success("No security issues found.")
        return

    from rich.table import Table

    table = Table(box=None, padding=(0, 2))
    table.add_column("Severity", style="bold")
    table.add_column("Path")
    table.add_column("Issue")

    for r in results:
        sev_style = {"critical": "red", "high": "red", "medium": "yellow", "low": "blue"}.get(
            r.get("severity", "low"), "white"
        )
        issue = "; ".join(r.get("risks", []))
        if r.get("recommendation"):
            issue = issue or r["recommendation"]
        table.add_row(f"[{sev_style}]{r.get('severity', 'low')}[/]", r["path"], issue)

    console.print(table)
    print_info(f"Found {len(results)} issue(s)")


@app.command()
def permissions(
    ctx: typer.Context,
    path: Annotated[str, typer.Argument(help="File or directory path.")],
) -> None:
    """Show file or directory permissions with risk assessment."""
    from preonic.services.audit_service import AuditService

    obj = get_context(ctx)

    try:
        result = AuditService.file_permissions(Path(path))
    except CommandError as exc:
        print_error(str(exc))
        raise typer.Exit(code=1) from exc

    if obj.json_mode:
        console.print(json.dumps(result, indent=2, default=str))
        return

    from rich.table import Table

    table = Table(show_header=False, box=None, padding=(0, 2))
    table.add_column("Property", style="bold cyan")
    table.add_column("Value")

    table.add_row("Path", result["path"])
    table.add_row("Type", result["type"])
    table.add_row("Owner", result["owner"])
    table.add_row("Group", result["group"])
    table.add_row("Mode", f"{result['mode']} ({result['octal']})")
    table.add_row("Size", f"{result['size_bytes']:,} bytes")

    if result["risks"]:
        for risk in result["risks"]:
            table.add_row("[red]Risk[/]", risk)

    console.print(table)
