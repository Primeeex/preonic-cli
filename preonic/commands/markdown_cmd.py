"""Markdown processing commands."""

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
    help="Convert, preview, and analyze Markdown files.",
)


@app.callback(invoke_without_command=True)
def _main(ctx: typer.Context) -> None:
    if ctx.invoked_subcommand is not None:
        return
    console.print("Use [cyan]'preonic markdown --help'[/] for available commands.")


@app.command()
def convert(
    ctx: typer.Context,
    file: Annotated[str | None, typer.Option("--file", "-f", help="Markdown file to read.")] = None,
    output: Annotated[str | None, typer.Option("--output", "-o", help="Output file path.")] = None,
    fmt: Annotated[
        str, typer.Option("--format", "-t", help="Output format: html, text, docx, pdf.")
    ] = "html",
    dry_run: Annotated[
        bool, typer.Option("--dry-run", help="Show what would be done without actually doing it.")
    ] = False,
    force: Annotated[
        bool,
        typer.Option("--force", help="Overwrite output without confirmation."),
    ] = False,
) -> None:
    """Convert Markdown to another format."""
    from preonic.services.markdown_service import MarkdownService

    obj = get_context(ctx)
    input_text: str | None = None

    if not file:
        import sys

        if not sys.stdin.isatty():
            input_text = sys.stdin.read()
        else:
            print_error("Provide --file or pipe Markdown content.")
            raise typer.Exit(code=1)

    if dry_run:
        if obj.json_mode:
            console.print(json.dumps({"dry_run": True, "file": file, "format": fmt}, indent=2))
        else:
            print_info(f"[DRY RUN] Would convert {file or 'stdin'} to {fmt}")
        return

    try:
        if fmt == "html":
            result = MarkdownService.convert_to_html(text=input_text, file=file)
            if output:
                Path(output).write_text(result, encoding="utf-8")
                print_success(f"HTML written to {output}")
            else:
                console.print(result)
        elif fmt == "text":
            result = MarkdownService.convert_to_text(text=input_text, file=file)
            if output:
                Path(output).write_text(result, encoding="utf-8")
                print_success(f"Text written to {output}")
            else:
                console.print(result)
        elif fmt == "docx":
            out = MarkdownService.convert_to_docx(
                output or "output.docx", text=input_text, file=file
            )
            print_success(f"DOCX written to {out}")
        elif fmt == "pdf":
            out = MarkdownService.convert_to_pdf(output or "output.pdf", text=input_text, file=file)
            print_success(f"PDF written to {out}")
        else:
            print_error(f"Unsupported format: {fmt}")
            raise typer.Exit(code=1)
    except CommandError as exc:
        print_error(str(exc))
        raise typer.Exit(code=1) from exc


@app.command()
def preview(
    ctx: typer.Context,
    file: Annotated[str | None, typer.Option("--file", "-f", help="Markdown file to read.")] = None,
    lines: Annotated[int, typer.Option("--lines", "-n", help="Number of lines to preview.")] = 10,
    raw: Annotated[
        bool, typer.Option("--raw", help="Show raw text instead of rendered preview.")
    ] = False,
) -> None:
    """Preview Markdown content (Rich-rendered by default)."""
    from preonic.services.markdown_service import MarkdownService

    obj = get_context(ctx)
    input_text: str | None = None

    if not file:
        import sys

        if not sys.stdin.isatty():
            input_text = sys.stdin.read()
        else:
            print_error("Provide --file or pipe Markdown content.")
            raise typer.Exit(code=1)

    if raw or obj.json_mode:
        result = MarkdownService.preview(text=input_text, file=file, lines=lines)
    else:
        result = MarkdownService.render_preview(text=input_text, file=file, max_lines=lines)

    if obj.json_mode:
        console.print(json.dumps({"preview": result, "lines": lines}, indent=2))
    else:
        console.print(result)


@app.command()
def extract(
    ctx: typer.Context,
    file: Annotated[str, typer.Argument(help="Markdown file path.")],
) -> None:
    """Extract metadata and front matter from Markdown."""
    from preonic.services.markdown_service import MarkdownService

    obj = get_context(ctx)

    try:
        data = MarkdownService.get_metadata(file=Path(file))
    except CommandError as exc:
        print_error(str(exc))
        raise typer.Exit(code=1) from exc

    if obj.json_mode:
        console.print(json.dumps(data, indent=2, default=str))
    else:
        from rich.table import Table

        table = Table(show_header=False, box=None, padding=(0, 2))
        table.add_column("Property", style="bold cyan")
        table.add_column("Value")

        table.add_row("Front matter", "yes" if data["has_front_matter"] else "no")
        if data["front_matter"]:
            for k, v in data["front_matter"].items():
                table.add_row(f"  {k}", v)
        table.add_row("Headings", str(data["headings"]))
        table.add_row("Links", str(data["links"]))
        table.add_row("Code blocks", str(data["code_blocks"]))
        table.add_row("Word count", str(data["word_count"]))
        table.add_row("Characters", str(data["character_count"]))
        table.add_row("Lines", str(data["line_count"]))
        table.add_row("Reading time", f"{data['reading_time_minutes']} min")

        console.print(table)


@app.command()
def info(
    ctx: typer.Context,
    file: Annotated[str, typer.Argument(help="Markdown file path.")],
) -> None:
    """Show Markdown file statistics."""
    from preonic.services.markdown_service import MarkdownService

    obj = get_context(ctx)

    try:
        data = MarkdownService.get_metadata(file=Path(file))
    except CommandError as exc:
        print_error(str(exc))
        raise typer.Exit(code=1) from exc

    if obj.json_mode:
        console.print(json.dumps(data, indent=2, default=str))
    else:
        from rich.table import Table

        table = Table(show_header=False, box=None, padding=(0, 2))
        table.add_column("Measure", style="bold cyan")
        table.add_column("Count")
        table.add_row("Word count", str(data["word_count"]))
        table.add_row("Characters", str(data["character_count"]))
        table.add_row("Lines", str(data["line_count"]))
        table.add_row("Headings", str(data["headings"]))
        table.add_row("Links", str(data["links"]))
        table.add_row("Code blocks", str(data["code_blocks"]))
        table.add_row("Reading time", f"{data['reading_time_minutes']} min")

        console.print(table)
