"""Shell completion commands."""

from __future__ import annotations

import json
from typing import Annotated

import typer

from preonic.core.context import get_context
from preonic.formatters.output import console, print_info

app = typer.Typer(
    invoke_without_command=True,
    help="Generate shell completion scripts.",
)

_SHELLS = {
    "bash": {
        "ext": "bash",
        "source": 'eval "$(_PREONIC_COMPLETE=bash_source preonic)"',
        "install": 'Add the line below to your ~/.bashrc:\n  eval "$(_PREONIC_COMPLETE=bash_source preonic)"',
    },
    "zsh": {
        "ext": "zsh",
        "source": 'eval "$(_PREONIC_COMPLETE=zsh_source preonic)"',
        "install": 'Add the line below to your ~/.zshrc:\n  eval "$(_PREONIC_COMPLETE=zsh_source preonic)"',
    },
    "fish": {
        "ext": "fish",
        "source": "preonic --fish-completion | source",
        "install": "Run the command below to enable completions:\n  preonic --fish-completion > ~/.config/fish/completions/preonic.fish",
    },
    "powershell": {
        "ext": "ps1",
        "source": "Invoke-Expression ($(preonic --powershell-completion))",
        "install": "Add the line below to your PowerShell profile:\n  Invoke-Expression ($(preonic --powershell-completion))",
    },
}


@app.callback(invoke_without_command=True)
def _main(
    ctx: typer.Context,
    shell: Annotated[
        str | None,
        typer.Argument(help="Shell type: bash, zsh, fish, or powershell"),
    ] = None,
    install: Annotated[
        bool, typer.Option("--install", "-i", help="Show installation instructions.")
    ] = False,
) -> None:
    """Generate shell completion script or show installation instructions."""
    if ctx.invoked_subcommand is not None:
        return

    obj = get_context(ctx)

    if shell is None:
        available = ", ".join(sorted(_SHELLS))
        if obj.json_mode:
            console.print(
                json.dumps(
                    {"error": "No shell specified", "available": list(_SHELLS.keys())}, indent=2
                )
            )
        else:
            console.print("Usage: [bold cyan]preonic completion <shell>[/]")
            console.print(f"Available shells: {available}")
        raise typer.Exit(code=1)

    shell_lower = shell.lower()
    if shell_lower not in _SHELLS:
        available = ", ".join(sorted(_SHELLS))
        if obj.json_mode:
            console.print(
                json.dumps(
                    {"error": f"Unknown shell: {shell}", "available": list(_SHELLS.keys())},
                    indent=2,
                )
            )
        else:
            console.print(f"[red]Unknown shell:[/] {shell}. Available: {available}")
        raise typer.Exit(code=1)

    shell_info = _SHELLS[shell_lower]

    if obj.json_mode:
        console.print(
            json.dumps(
                {
                    "shell": shell_lower,
                    "extension": shell_info["ext"],
                    "source_command": shell_info["source"],
                    "install_instructions": shell_info["install"],
                },
                indent=2,
            )
        )
    elif install:
        print_info(f"[bold]{shell_info['install']}[/]")
    else:
        print_info(f"To enable {shell_lower} completions:")
        console.print(f"  [bold cyan]{shell_info['source']}[/]")
        console.print()
        print_info("Or use --install for detailed instructions:")
        console.print(f"  [bold cyan]preonic completion {shell_lower} --install[/]")
