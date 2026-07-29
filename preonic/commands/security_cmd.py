"""Security commands — entropy, hash, token, encrypt, decrypt, audit, permissions."""

from __future__ import annotations

import hashlib
import json as json_mod
import re
import string
from pathlib import Path
from typing import Annotated, Any

import typer

from preonic.core.context import get_context
from preonic.exceptions import CommandError
from preonic.formatters.output import console, print_error, print_info, print_success, print_warning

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
        console.print(json_mod.dumps(result, indent=2, default=str))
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
        console.print(json_mod.dumps(result, indent=2, default=str))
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
            json_mod.dumps({"tokens": tokens, "type": token_type, "length": length}, indent=2)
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
            console.print(json_mod.dumps(result, indent=2))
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
        console.print(json_mod.dumps(result, indent=2, default=str))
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
        console.print(json_mod.dumps(result, indent=2, default=str))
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
        console.print(json_mod.dumps(results, indent=2, default=str))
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
        console.print(json_mod.dumps(result, indent=2, default=str))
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


@app.command(name="password-audit")
def password_audit(
    ctx: typer.Context,
    file_or_text: Annotated[
        str, typer.Argument(help="Password text or path to a file with one password per line.")
    ],
) -> None:
    """Audit passwords against common breach patterns and weaknesses."""
    obj = get_context(ctx)

    keyboard_rows: list[str] = [
        "qwertyuiop",
        "asdfghjkl",
        "zxcvbnm",
        "1234567890",
    ]

    common_passwords: frozenset[str] = frozenset(
        {
            "password",
            "123456",
            "12345678",
            "qwerty",
            "abc123",
            "monkey",
            "master",
            "dragon",
            "login",
            "princess",
            "football",
            "shadow",
            "sunshine",
            "trustno1",
            "iloveyou",
            "batman",
            "access",
            "hello",
            "charlie",
            "letmein",
            "welcome",
            "password1",
            "admin",
            "passw0rd",
            "pass",
            "test",
            "guest",
        }
    )

    def _check_length(pw: str) -> list[str]:
        issues: list[str] = []
        if len(pw) < 8:
            issues.append("Too short (< 8 characters)")
        elif len(pw) < 12:
            issues.append("Short (12+ characters recommended)")
        return issues

    def _check_common(pw: str) -> list[str]:
        issues: list[str] = []
        if pw.lower() in common_passwords:
            issues.append("Found in common password lists")
        return issues

    def _check_patterns(pw: str) -> list[str]:
        issues: list[str] = []
        if re.search(r"(.)\1{2,}", pw):
            issues.append("Contains 3+ repeated characters")
        if re.search(r"(012|123|234|345|456|567|678|789|890)", pw):
            issues.append("Contains sequential digits")
        if re.search(
            r"(abc|bcd|cde|def|efg|fgh|ghi|hij|ijk|jkl|klm|lmn|mno|nop|opq|pqr|qrs|rst|stu|tuv|uvw|vwx|wxy|xyz)",
            pw.lower(),
        ):
            issues.append("Contains sequential letters")
        return issues

    def _check_keyboard_walks(pw: str) -> list[str]:
        issues: list[str] = []
        lower = pw.lower()
        for row in keyboard_rows:
            for i in range(len(lower) - 2):
                segment = lower[i : i + 3]
                if segment in row or segment[::-1] in row:
                    issues.append("Contains keyboard walk pattern")
                    return issues
        return issues

    def _check_charset(pw: str) -> list[str]:
        issues: list[str] = []
        has_lower = any(c.islower() for c in pw)
        has_upper = any(c.isupper() for c in pw)
        has_digit = any(c.isdigit() for c in pw)
        has_special = any(c in string.punctuation for c in pw)
        variety = sum([has_lower, has_upper, has_digit, has_special])
        if variety <= 1:
            issues.append("Uses only one character type")
        elif variety == 2:
            issues.append("Uses only two character types")
        return issues

    def _analyze(pw: str) -> dict[str, Any]:
        issues: list[str] = []
        issues.extend(_check_length(pw))
        issues.extend(_check_common(pw))
        issues.extend(_check_patterns(pw))
        issues.extend(_check_keyboard_walks(pw))
        issues.extend(_check_charset(pw))

        is_weak = len(issues) >= 3
        return {"password": pw, "issues": issues, "is_weak": is_weak}

    passwords: list[str] = []
    input_path = Path(file_or_text)
    if input_path.is_file():
        try:
            lines = input_path.read_text(encoding="utf-8").splitlines()
            for line in lines:
                stripped = line.strip()
                if stripped:
                    passwords.append(stripped)
        except OSError as exc:
            print_error(f"Failed to read file: {exc}")
            raise typer.Exit(code=1) from exc
    else:
        passwords.append(file_or_text)

    results = [_analyze(pw) for pw in passwords]

    weak_count = sum(1 for r in results if r["is_weak"])
    total_issues = sum(len(r["issues"]) for r in results)

    if obj.json_mode:
        console.print(json_mod.dumps(results, indent=2))
        return

    if not results:
        print_info("No passwords to audit.")
        return

    from rich.table import Table

    table = Table(box=None, padding=(0, 2))
    table.add_column("Password", style="bold")
    table.add_column("Issues")
    table.add_column("Status")

    for r in results:
        status = "[red]WEAK[/]" if r["is_weak"] else "[green]OK[/]"
        issue_text = "; ".join(r["issues"]) if r["issues"] else "No issues found"
        table.add_row(r["password"], issue_text, status)

    console.print(table)
    print_info(
        f"Audited {len(results)} password(s), {weak_count} weak, {total_issues} total issue(s)"
    )

    if weak_count:
        print_warning(f"{weak_count} password(s) flagged as weak")


@app.command()
def certificates(
    ctx: typer.Context,
    path: Annotated[str, typer.Argument(help="Path to PEM or DER certificate file.")],
) -> None:
    """Show certificate information from PEM or DER files."""
    import ssl

    obj = get_context(ctx)
    cert_path = Path(path)

    if not cert_path.is_file():
        print_error(f"File not found: {path}")
        raise typer.Exit(code=1)

    try:
        raw_data = cert_path.read_bytes()
    except OSError as exc:
        print_error(f"Failed to read file: {exc}")
        raise typer.Exit(code=1) from exc

    cert_pem: bytes
    if b"-----BEGIN CERTIFICATE-----" in raw_data:
        cert_pem = raw_data
    else:
        try:
            cert_pem = ssl.DER_cert_to_PEM_cert(raw_data).encode("utf-8")
        except Exception as exc:
            print_error(f"Failed to parse certificate: {exc}")
            raise typer.Exit(code=1) from exc

    try:
        from cryptography import x509

        cert = x509.load_pem_x509_certificate(cert_pem)
    except Exception as exc:
        print_error(f"Failed to load certificate: {exc}")
        raise typer.Exit(code=1) from exc

    subject_str = ", ".join(
        f"{attr.oid._name}={attr.value.decode() if isinstance(attr.value, bytes) else attr.value}"
        for attr in cert.subject
    )
    issuer_str = ", ".join(
        f"{attr.oid._name}={attr.value.decode() if isinstance(attr.value, bytes) else attr.value}"
        for attr in cert.issuer
    )

    cert_info: dict[str, Any] = {
        "file": str(cert_path),
        "subject": subject_str,
        "issuer": issuer_str,
        "serial_number": format(cert.serial_number, "x"),
        "not_valid_before": cert.not_valid_before_utc.isoformat(),
        "not_valid_after": cert.not_valid_after_utc.isoformat(),
        "version": cert.version.name,
        "signature_algorithm": cert.signature_algorithm_oid._name,
        "is_expired": cert.not_valid_after_utc
        < __import__("datetime").datetime.now(tz=__import__("datetime").timezone.utc),
    }

    if hasattr(cert, "extensions"):
        try:
            san = cert.extensions.get_extension_for_class(x509.SubjectAlternativeName)
            cert_info["sans"] = [str(name) for name in san.value]
        except x509.ExtensionNotFound:
            cert_info["sans"] = []

    if obj.json_mode:
        console.print(json_mod.dumps(cert_info, indent=2, default=str))
        return

    from rich.table import Table

    table = Table(show_header=False, box=None, padding=(0, 2))
    table.add_column("Property", style="bold cyan")
    table.add_column("Value")

    table.add_row("Subject", cert_info["subject"])
    table.add_row("Issuer", cert_info["issuer"])
    table.add_row("Serial", cert_info["serial_number"])
    table.add_row("Version", cert_info["version"])
    table.add_row("Signature Algorithm", cert_info["signature_algorithm"])
    table.add_row("Valid From", cert_info["not_valid_before"])
    table.add_row("Valid Until", cert_info["not_valid_after"])

    if cert_info.get("is_expired"):
        table.add_row("Status", "[red]EXPIRED[/]")
    else:
        table.add_row("Status", "[green]VALID[/]")

    if cert_info.get("sans"):
        table.add_row("SANs", ", ".join(cert_info["sans"]))

    console.print(table)


@app.command(name="hash-tree")
def hash_tree(
    ctx: typer.Context,
    directory: Annotated[str, typer.Argument(help="Directory to compute integrity hashes for.")],
    algorithm: Annotated[str, typer.Option("--algo", "-a", help="Hash algorithm.")] = "sha256",
) -> None:
    """Compute SHA-256 hash tree for directory integrity verification."""
    obj = get_context(ctx)
    dir_path = Path(directory)

    if not dir_path.is_dir():
        print_error(f"Directory not found: {directory}")
        raise typer.Exit(code=1)

    algo = algorithm.lower()
    if algo not in hashlib.algorithms_available:
        print_error(f"Unknown algorithm: {algo}")
        raise typer.Exit(code=1)

    files = sorted(f for f in dir_path.rglob("*") if f.is_file())
    if not files:
        print_info("No files found in directory.")
        return

    file_hashes: dict[str, str] = {}
    for file_path in files:
        h = hashlib.new(algo)
        try:
            with open(file_path, "rb") as f:
                while chunk := f.read(8192):
                    h.update(chunk)
            rel = str(file_path.relative_to(dir_path))
            file_hashes[rel] = h.hexdigest()
        except OSError:
            continue

    tree_hash = hashlib.new(algo)
    for rel_path in sorted(file_hashes):
        tree_hash.update(file_hashes[rel_path].encode("utf-8"))
    root_hash = tree_hash.hexdigest()

    data: dict[str, Any] = {
        "algorithm": algo,
        "directory": str(dir_path.resolve()),
        "root_hash": root_hash,
        "file_count": len(file_hashes),
        "files": file_hashes,
    }

    if obj.json_mode:
        console.print(json_mod.dumps(data, indent=2))
        return

    from rich.table import Table

    table = Table(box=None, padding=(0, 2))
    table.add_column("File", style="bold")
    table.add_column("Hash", style="cyan")

    for rel_path, file_hash in file_hashes.items():
        table.add_row(rel_path, file_hash)

    console.print(table)
    console.print(f"\n  [bold]{algo.upper()} root hash:[/] {root_hash}")
    print_info(f"Hashed {len(file_hashes)} file(s)")
