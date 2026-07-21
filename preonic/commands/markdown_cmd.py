"""Markdown processing commands."""

from __future__ import annotations

import json as json_mod
import re
from pathlib import Path
from typing import Annotated, TypedDict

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
            console.print(json_mod.dumps({"dry_run": True, "file": file, "format": fmt}, indent=2))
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
        console.print(json_mod.dumps({"preview": result, "lines": lines}, indent=2))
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
        console.print(json_mod.dumps(data, indent=2, default=str))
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
        console.print(json_mod.dumps(data, indent=2, default=str))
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


class _HeaderEntry(TypedDict):
    level: int
    text: str
    anchor: str


@app.command()
def toc(
    ctx: typer.Context,
    file: Annotated[str, typer.Argument(help="Markdown file path.")],
    max_depth: Annotated[
        int, typer.Option("--max-depth", "-d", help="Maximum header depth to include.")
    ] = 3,
    json_output: Annotated[bool, typer.Option("--json", help="Output as JSON.")] = False,
) -> None:
    """Generate a table of contents from Markdown headers."""
    obj = get_context(ctx)
    use_json = json_output or obj.json_mode

    try:
        content = Path(file).read_text(encoding="utf-8")
    except Exception as exc:
        print_error(str(exc))
        raise typer.Exit(code=1) from exc

    headers: list[_HeaderEntry] = []
    in_code_block = False

    for line in content.splitlines():
        stripped = line.strip()
        if stripped.startswith("```"):
            in_code_block = not in_code_block
            continue
        if in_code_block:
            continue
        match = re.match(r"^(#{1,6})\s+(.+)$", stripped)
        if match:
            level = len(match.group(1))
            if level <= max_depth:
                text = match.group(2).strip()
                anchor = re.sub(r"[^\w\s-]", "", text.lower())
                anchor = re.sub(r"\s+", "-", anchor).strip("-")
                headers.append({"level": level, "text": text, "anchor": anchor})

    if use_json:
        console.print(json_mod.dumps({"headers": headers}, indent=2))
        return

    if not headers:
        print_info("No headers found.")
        return

    from rich.table import Table

    table = Table(show_header=True, box=None, padding=(0, 2))
    table.add_column("Level", style="bold cyan", width=6)
    table.add_column("Header")
    table.add_column("Anchor", style="dim")

    for h in headers:
        indent = "  " * (h["level"] - 1)
        table.add_row(str(h["level"]), f"{indent}{h['text']}", f"#{h['anchor']}")

    console.print(table)
    print_success(f"{len(headers)} header(s) found.")


@app.command()
def lint(
    ctx: typer.Context,
    file: Annotated[str, typer.Argument(help="Markdown file path.")],
    json_output: Annotated[bool, typer.Option("--json", help="Output as JSON.")] = False,
) -> None:
    """Basic Markdown linting for common issues."""
    obj = get_context(ctx)
    use_json = json_output or obj.json_mode

    try:
        content = Path(file).read_text(encoding="utf-8")
    except Exception as exc:
        print_error(str(exc))
        raise typer.Exit(code=1) from exc

    lines = content.splitlines()
    issues: list[dict[str, str]] = []
    in_code_block = False
    prev_blank_count = 0

    for i, line in enumerate(lines, start=1):
        stripped = line.strip()

        if stripped.startswith("```"):
            in_code_block = not in_code_block
            continue

        if in_code_block:
            continue

        if not stripped:
            prev_blank_count += 1
            continue

        if prev_blank_count >= 2:
            issues.append(
                {
                    "line": str(i),
                    "rule": "multiple-blank-lines",
                    "description": "Multiple consecutive blank lines.",
                }
            )
        prev_blank_count = 0

        if stripped.startswith("#"):
            if not re.match(r"^#{1,6}\s+\S", line):
                issues.append(
                    {
                        "line": str(i),
                        "rule": "header-no-space",
                        "description": "Header missing space after '#'.",
                    }
                )

            if line != line.lstrip():
                issues.append(
                    {
                        "line": str(i),
                        "rule": "header-leading-space",
                        "description": "Header has leading whitespace.",
                    }
                )

            if i > 1:
                prev_line = lines[i - 2]
                if prev_line.strip() and not prev_line.strip().startswith("```"):
                    issues.append(
                        {
                            "line": str(i),
                            "rule": "missing-blank-line-before-header",
                            "description": "Missing blank line before header.",
                        }
                    )

            if i < len(lines):
                next_line = lines[i]
                if next_line.strip() and not next_line.strip().startswith("#"):
                    issues.append(
                        {
                            "line": str(i),
                            "rule": "missing-blank-line-after-header",
                            "description": "Missing blank line after header.",
                        }
                    )

        if line != line.rstrip("\n\r") or line.rstrip("\n\r") != line.rstrip("\n\r").rstrip():
            issues.append(
                {
                    "line": str(i),
                    "rule": "trailing-whitespace",
                    "description": "Trailing whitespace on line.",
                }
            )

    if in_code_block:
        issues.append(
            {
                "line": str(len(lines)),
                "rule": "unmatched-code-fence",
                "description": "Unmatched code fence (missing closing ```).",
            }
        )

    if use_json:
        console.print(
            json_mod.dumps({"file": file, "issues": issues, "count": len(issues)}, indent=2)
        )
        return

    if not issues:
        print_success("No issues found.")
        return

    from rich.table import Table

    table = Table(title=f"Lint results for {file}", show_header=True, box=None, padding=(0, 2))
    table.add_column("Line", style="bold cyan", width=6)
    table.add_column("Rule", style="bold yellow")
    table.add_column("Description")

    for issue in issues:
        table.add_row(issue["line"], issue["rule"], issue["description"])

    console.print(table)
    print_error(f"{len(issues)} issue(s) found.")


@app.command()
def stats(
    ctx: typer.Context,
    file: Annotated[str, typer.Argument(help="Markdown file path.")],
    json_output: Annotated[bool, typer.Option("--json", help="Output as JSON.")] = False,
) -> None:
    """Show statistics about a Markdown file."""
    obj = get_context(ctx)
    use_json = json_output or obj.json_mode

    try:
        content = Path(file).read_text(encoding="utf-8")
    except Exception as exc:
        print_error(str(exc))
        raise typer.Exit(code=1) from exc

    lines_list = content.splitlines()
    line_count = len(lines_list)
    char_count = len(content)
    word_count = len(content.split())

    header_counts: dict[str, int] = {}
    code_block_count = 0
    in_code_block = False
    link_count = 0
    image_count = 0

    for line in lines_list:
        stripped = line.strip()

        if stripped.startswith("```"):
            in_code_block = not in_code_block
            if in_code_block:
                code_block_count += 1
            continue

        if in_code_block:
            continue

        match = re.match(r"^(#{1,6})\s+", stripped)
        if match:
            level_key = f"h{len(match.group(1))}"
            header_counts[level_key] = header_counts.get(level_key, 0) + 1

        link_count += len(re.findall(r"(?<!!)\[([^\]]+)\]\([^)]+\)", line))
        image_count += len(re.findall(r"!\[([^\]]*)\]\([^)]+\)", line))

    if in_code_block:
        code_block_count += 1

    total_headers = sum(header_counts.values())

    data = {
        "file": file,
        "word_count": word_count,
        "line_count": line_count,
        "character_count": char_count,
        "header_count": total_headers,
        "headers_by_level": header_counts,
        "code_block_count": code_block_count,
        "link_count": link_count,
        "image_count": image_count,
    }

    if use_json:
        console.print(json_mod.dumps(data, indent=2))
        return

    from rich.table import Table

    table = Table(show_header=False, box=None, padding=(0, 2))
    table.add_column("Measure", style="bold cyan")
    table.add_column("Count")

    table.add_row("Lines", str(line_count))
    table.add_row("Words", str(word_count))
    table.add_row("Characters", str(char_count))
    table.add_row("Headers", str(total_headers))
    for level in sorted(header_counts):
        table.add_row(f"  {level}", str(header_counts[level]))
    table.add_row("Code blocks", str(code_block_count))
    table.add_row("Links", str(link_count))
    table.add_row("Images", str(image_count))

    console.print(table)
