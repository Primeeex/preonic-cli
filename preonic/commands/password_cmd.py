"""Password generation and management commands."""

from __future__ import annotations

import json
from typing import Annotated

import typer

from preonic.core.context import get_context
from preonic.formatters.output import console, print_error, print_info, print_success

app = typer.Typer(
    invoke_without_command=True,
    help="Generate and analyze passwords.",
)


@app.callback(invoke_without_command=True)
def _main(ctx: typer.Context) -> None:
    if ctx.invoked_subcommand is not None:
        return
    console.print(
        "[bold]preonic password[/] — Use [cyan]preonic password --help[/] for subcommands."
    )


@app.command()
def generate(
    ctx: typer.Context,
    length: Annotated[int, typer.Option("--length", "-l", help="Length of each password.")] = 20,
    count: Annotated[
        int, typer.Option("--count", "-n", help="Number of passwords to generate.")
    ] = 1,
    no_numbers: Annotated[bool, typer.Option("--no-numbers", help="Exclude numbers.")] = False,
    no_symbols: Annotated[bool, typer.Option("--no-symbols", help="Exclude symbols.")] = False,
    no_uppercase: Annotated[
        bool, typer.Option("--no-uppercase", help="Exclude uppercase letters.")
    ] = False,
    no_lowercase: Annotated[
        bool, typer.Option("--no-lowercase", help="Exclude lowercase letters.")
    ] = False,
    ambiguous: Annotated[
        bool, typer.Option("--ambiguous", help="Include ambiguous characters (O0Il1).")
    ] = False,
    pronounceable: Annotated[
        bool, typer.Option("--pronounceable", help="Generate pronounceable passwords.")
    ] = False,
    diceware: Annotated[
        bool, typer.Option("--diceware", help="Generate Diceware passphrases.")
    ] = False,
    word_count: Annotated[int, typer.Option("--words", help="Number of Diceware words.")] = 6,
    copy: Annotated[
        bool, typer.Option("--copy", "-c", help="Copy first password to clipboard.")
    ] = False,
) -> None:
    """Generate secure random passwords.

    Shell quoting for special characters:
      Use quotes when analyzing passwords with shell metacharacters:

      \b
      preonic password strength 'P@$$w0rd!<>'
      preonic password strength "MyP@ss&Tokens"
      preonic password entropy 'p@ss(word)'
      preonic password check 'P@$$w0rd|backup'

    Shell metacharacters like () <> | & $ * must be quoted
    in POSIX shells because the shell interprets them before
    PREONICCLI receives the arguments.
    """
    from preonic.services.password import PasswordService

    obj = get_context(ctx)

    if pronounceable:
        passwords = [PasswordService.generate_pronounceable(length=length) for _ in range(count)]
    elif diceware:
        passwords = [PasswordService.generate_diceware(word_count=word_count) for _ in range(count)]
    else:
        passwords = PasswordService.generate(
            length=length,
            numbers=not no_numbers,
            symbols=not no_symbols,
            uppercase=not no_uppercase,
            lowercase=not no_lowercase,
            exclude_ambiguous=not ambiguous,
            count=count,
        )

    if not passwords:
        print_error("No passwords generated")
        raise typer.Exit(code=1)

    if obj.json_mode:
        console.print(json.dumps({"passwords": [str(p) for p in passwords]}, indent=2))
    else:
        for pwd in passwords:
            console.print(f"  [bold cyan]{pwd}[/]")

    if copy and passwords:
        if PasswordService.copy_to_clipboard(str(passwords[0])):
            print_info("First password copied to clipboard")
        else:
            print_error("Clipboard copy not available (install xclip, pbcopy, or wl-copy)")


@app.command()
def strength(
    ctx: typer.Context,
    password: Annotated[str, typer.Argument(help="The password to analyze.")],
) -> None:
    """Analyze the strength of a password."""
    from preonic.services.password import PasswordService

    obj = get_context(ctx)
    result = PasswordService.strength(password)

    if obj.json_mode:
        console.print(json.dumps(result, indent=2))
    else:
        from rich.panel import Panel
        from rich.progress import BarColumn, Progress, TextColumn
        from rich.table import Table

        table = Table(show_header=False, box=None, padding=(0, 2))
        table.add_column("Property", style="bold cyan")
        table.add_column("Value")

        table.add_row("Length", str(result["length"]))
        table.add_row("Score", f"{result['score']}/100")
        table.add_row("Label", f"[bold]{result['label'].upper()}[/]")
        table.add_row("Lowercase", "yes" if result["has_lowercase"] else "no")
        table.add_row("Uppercase", "yes" if result["has_uppercase"] else "no")
        table.add_row("Digits", "yes" if result["has_digit"] else "no")
        table.add_row("Symbols", "yes" if result["has_symbol"] else "no")

        if result.get("feedback"):
            table.add_row("Feedback", ", ".join(result["feedback"]))

        progress = Progress(
            TextColumn("[progress.description]{task.description}"),
            BarColumn(),
            TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
        )
        task = progress.add_task("Strength", total=100)
        progress.update(task, completed=result["score"])

        console.print(Panel(table, title="[bold]Password Strength[/]", border_style="cyan"))
        console.print(progress)


@app.command()
def entropy(
    ctx: typer.Context,
    password: Annotated[str, typer.Argument(help="The password to analyze.")],
) -> None:
    """Calculate the Shannon entropy of a password."""
    from preonic.services.password import PasswordService

    obj = get_context(ctx)
    ent = PasswordService.entropy(password)

    if obj.json_mode:
        console.print(json.dumps({"entropy": ent, "password_length": len(password)}, indent=2))
    else:
        console.print(f"  [bold cyan]Entropy:[/] {ent:.2f} bits")
        if ent < 30:
            console.print("  [yellow]Very weak — easily guessed[/]")
        elif ent < 50:
            console.print("  [yellow]Weak — may be guessable[/]")
        elif ent < 80:
            console.print("  [green]Moderate — suitable for most uses[/]")
        else:
            console.print("  [bold green]Strong — resistant to guessing[/]")


@app.command()
def check(
    ctx: typer.Context,
    password: Annotated[str, typer.Argument(help="The password to check.")],
) -> None:
    """Check a password against common rules and patterns."""
    from preonic.services.password import PasswordService

    obj = get_context(ctx)
    result = PasswordService.check(password)

    if obj.json_mode:
        console.print(json.dumps(result, indent=2))
    elif result["valid"]:
        print_success("Password meets all requirements")
        if result.get("score"):
            console.print(f"  Score: {result['score']['score']}/100 ({result['score']['label']})")
    else:
        print_error("Password check failed")
        for issue in result.get("issues", []):
            console.print(f"  [red]- {issue}[/]")
        for suggestion in result.get("suggestions", []):
            console.print(f"  [yellow]! {suggestion}[/]")
