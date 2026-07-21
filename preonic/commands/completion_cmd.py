"""Shell completion commands."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Annotated

import typer

from preonic.core.context import get_context
from preonic.formatters.output import console, print_info, print_success

app = typer.Typer(
    invoke_without_command=True,
    help="Generate and install shell completion scripts.",
)


def _gen_completion(shell: str) -> str:
    """Generate a shell completion script using Click's API."""
    from typing import TYPE_CHECKING, cast

    from click.shell_completion import get_completion_class
    from typer.main import get_command

    if TYPE_CHECKING:
        import click.core

    from preonic.cli import create_app

    app = create_app()
    cmd = get_command(app)
    comp_cls = get_completion_class(shell)
    if comp_cls is None:
        return ""
    comp = comp_cls(cast("click.core.Command", cmd), {}, "preonic", "_PREONIC_COMPLETE")
    return comp.source()


def _install_instruction(shell: str, source_cmd: str, rc_file: str) -> None:
    print_info(f"To enable {shell} completion, add this to ~/{rc_file}:")
    console.print(f"  [bold cyan]{source_cmd}[/]")
    console.print()
    print_info(f"Or run: [bold cyan]preonic completion {shell} --install[/]")


def _auto_install(source_cmd: str, rc_path: Path, shell: str) -> None:
    line = source_cmd + "\n"
    if rc_path.exists():
        existing = rc_path.read_text()
        if source_cmd in existing:
            print_info(f"{shell} completion already enabled in ~/{rc_path.name}")
            return
    rc_path.parent.mkdir(parents=True, exist_ok=True)
    with open(rc_path, "a") as f:
        f.write(f"\n# preonic completion\n{line}")
    print_success(f"Installed {shell} completion to ~/{rc_path.name}")
    print_info(f"Restart your shell or run: [bold cyan]source ~/{rc_path.name}[/]")


@app.callback(invoke_without_command=True)
def _main(
    ctx: typer.Context,
) -> None:
    if ctx.invoked_subcommand is not None:
        return
    console.print("Usage: [bold cyan]preonic completion <shell>[/]")
    console.print("Available shells: bash, zsh, fish, powershell")
    console.print()
    console.print("Examples:")
    console.print("  [cyan]preonic completion bash[/]        Show instructions")
    console.print("  [cyan]preonic completion bash --install[/]  Auto-install")
    console.print("  [cyan]preonic completion zsh[/]         Show instructions")
    console.print("  [cyan]preonic completion fish[/]        Show instructions")


@app.command()
def bash(
    ctx: typer.Context,
    install: Annotated[
        bool, typer.Option("--install", "-i", help="Install completions automatically.")
    ] = False,
) -> None:
    """Generate and optionally install Bash completions."""
    obj = get_context(ctx)
    source_cmd = 'eval "$(_PREONIC_COMPLETE=bash_source preonic)"'

    if obj.json_mode:
        console.print(json.dumps({"shell": "bash", "source": source_cmd}, indent=2))
        return

    if install:
        _auto_install(source_cmd, Path.home() / ".bashrc", "bash")
    else:
        _install_instruction("bash", source_cmd, ".bashrc")


@app.command()
def zsh(
    ctx: typer.Context,
    install: Annotated[
        bool, typer.Option("--install", "-i", help="Install completions automatically.")
    ] = False,
) -> None:
    """Generate and optionally install Zsh completions."""
    obj = get_context(ctx)
    source_cmd = 'eval "$(_PREONIC_COMPLETE=zsh_source preonic)"'

    if obj.json_mode:
        console.print(json.dumps({"shell": "zsh", "source": source_cmd}, indent=2))
        return

    if install:
        _auto_install(source_cmd, Path.home() / ".zshrc", "zsh")
    else:
        _install_instruction("zsh", source_cmd, ".zshrc")


@app.command()
def fish(
    ctx: typer.Context,
    install: Annotated[
        bool, typer.Option("--install", "-i", help="Install completions automatically.")
    ] = False,
) -> None:
    """Generate and optionally install Fish completions."""
    obj = get_context(ctx)
    fish_dir = Path.home() / ".config" / "fish" / "completions"
    fish_file = fish_dir / "preonic.fish"
    source_cmd = "eval (env _PREONIC_COMPLETE=fish_source preonic | source)"

    if obj.json_mode:
        console.print(json.dumps({"shell": "fish", "source": source_cmd}, indent=2))
        return

    if install:
        fish_dir.mkdir(parents=True, exist_ok=True)
        script = _gen_completion("fish")
        if script:
            fish_file.write_text(script + "\n")
            print_success(f"Installed fish completion to {fish_file}")
            print_info("Restart your fish shell to enable completions.")
        else:
            _install_instruction("fish", source_cmd, ".config/fish/completions/")
    else:
        _install_instruction("fish", source_cmd, ".config/fish/completions/")


@app.command()
def powershell(
    ctx: typer.Context,
    install: Annotated[
        bool, typer.Option("--install", "-i", help="Install completions automatically.")
    ] = False,
) -> None:
    """Generate and optionally install PowerShell completions."""
    obj = get_context(ctx)
    source_cmd = "Invoke-Expression ($(preonic --powershell-completion))"

    if obj.json_mode:
        console.print(json.dumps({"shell": "powershell", "source": source_cmd}, indent=2))
        return

    if install:
        profile = Path.home() / ".config" / "powershell" / "profile.ps1"
        _auto_install(source_cmd, profile, "powershell")
    else:
        _install_instruction("powershell", source_cmd, ".config/powershell/profile.ps1")
