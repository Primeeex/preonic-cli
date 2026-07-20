"""Markdown conversion and analysis service."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

from preonic.exceptions import CommandError

__all__ = [
    "MarkdownService",
]

_WORDS_PER_MINUTE = 200


class MarkdownService:
    """Convert, extract, preview, and analyze Markdown content."""

    @staticmethod
    def _get_markdown_content(path: Path | None, text: str | None) -> str:
        if path:
            return path.read_text(encoding="utf-8")
        if text is not None:
            return text
        raise CommandError("No input provided. Supply text or --file.")

    @staticmethod
    def convert_to_html(text: str | None = None, *, file: str | Path | None = None) -> str:
        content = MarkdownService._get_markdown_content(Path(file) if file else None, text)
        try:
            import markdown as md_lib
        except ImportError:
            raise CommandError(
                "markdown library required. Install with: pip install markdown"
            ) from None

        result: str = md_lib.markdown(
            content,
            extensions=["extra", "codehilite", "tables", "fenced_code", "toc"],
        )
        return result

    @staticmethod
    def convert_to_text(text: str | None = None, *, file: str | Path | None = None) -> str:
        html = MarkdownService.convert_to_html(text, file=file)
        import html as html_mod

        text_only = re.sub(r"<[^>]+>", " ", html)
        text_only = html_mod.unescape(text_only)
        text_only = re.sub(r"\s+", " ", text_only).strip()
        return text_only

    @staticmethod
    def convert_to_docx(
        output: str | Path,
        text: str | None = None,
        *,
        file: str | Path | None = None,
    ) -> Path:
        try:
            from docx import Document
        except ImportError:
            raise CommandError(
                "python-docx required. Install with: pip install python-docx"
            ) from None

        html = MarkdownService.convert_to_html(text, file=file)
        doc = Document()
        doc.add_heading("Document", 0)
        doc.add_paragraph(html)
        out = Path(output)
        doc.save(str(out))
        return out

    @staticmethod
    def convert_to_pdf(
        output: str | Path,
        text: str | None = None,
        *,
        file: str | Path | None = None,
    ) -> Path:
        try:
            from fpdf import FPDF
        except ImportError:
            raise CommandError(
                "fpdf2 is required for PDF conversion. Install with: pip install fpdf2"
            ) from None

        html = MarkdownService.convert_to_html(text, file=file)
        pdf = FPDF()
        pdf.add_page()
        pdf.set_auto_page_break(auto=True, margin=15)
        pdf.set_font("Helvetica", size=11)
        effective_w = pdf.w - pdf.l_margin - pdf.r_margin

        from html.parser import HTMLParser

        class HTMLStripper(HTMLParser):
            def __init__(self) -> None:
                super().__init__()
                self.text_parts: list[str] = []

            def handle_data(self, data: str) -> None:
                self.text_parts.append(data)

            def get_text(self) -> str:
                return "".join(self.text_parts)

        stripper = HTMLStripper()
        stripper.feed(html)
        clean_text = stripper.get_text()

        for line in clean_text.split("\n"):
            line = line.strip()
            if line:
                pdf.set_x(pdf.l_margin)
                pdf.multi_cell(effective_w, 6, line)
            else:
                pdf.ln(2)

        out = Path(output)
        pdf.output(str(out))
        return out

    @staticmethod
    def get_metadata(text: str | None = None, *, file: str | Path | None = None) -> dict[str, Any]:
        content = MarkdownService._get_markdown_content(Path(file) if file else None, text)
        lines = content.split("\n")
        front_matter: dict[str, Any] = {}
        body_lines: list[str] = []
        in_front_matter = False
        fm_line_count = 0

        for i, line in enumerate(lines):
            if i == 0 and line.strip() == "---":
                in_front_matter = True
                continue
            if in_front_matter:
                if line.strip() == "---":
                    in_front_matter = False
                    fm_line_count = i + 1
                    continue
                if ":" in line:
                    key, _, val = line.partition(":")
                    front_matter[key.strip()] = val.strip()
            else:
                if i >= fm_line_count:
                    body_lines.append(line)

        body = "\n".join(body_lines).strip()

        heading_count = len(re.findall(r"^#{1,6}\s+", content, re.MULTILINE))
        link_count = len(re.findall(r"\[([^\]]+)\]\(([^)]+)\)", content))
        code_block_count = len(re.findall(r"```", content)) // 2
        word_count = len(body.split()) if body else 0

        reading_time_min = max(1, round(word_count / _WORDS_PER_MINUTE, 1)) if word_count else 0

        return {
            "has_front_matter": bool(front_matter),
            "front_matter": front_matter,
            "headings": heading_count,
            "links": link_count,
            "code_blocks": code_block_count,
            "word_count": word_count,
            "character_count": len(content),
            "line_count": len(lines),
            "reading_time_minutes": reading_time_min,
        }

    @staticmethod
    def preview(
        text: str | None = None,
        *,
        file: str | Path | None = None,
        lines: int = 10,
    ) -> str:
        content = MarkdownService._get_markdown_content(Path(file) if file else None, text)
        preview_lines = content.split("\n")[:lines]
        result = "\n".join(preview_lines)
        if len(content.split("\n")) > lines:
            result += "\n..."
        return result

    @staticmethod
    def render_preview(
        text: str | None = None,
        *,
        file: str | Path | None = None,
        max_lines: int = 30,
    ) -> str:
        """Render a Rich-formatted preview of Markdown content."""
        content = MarkdownService._get_markdown_content(Path(file) if file else None, text)
        from io import StringIO

        from rich.console import Console
        from rich.markdown import Markdown as RichMarkdown
        from rich.syntax import Syntax

        buf = StringIO()
        c = Console(file=buf, width=80)

        lines = content.split("\n")
        display_lines: list[str] = []
        code_block = False
        code_lang = ""
        code_buffer: list[str] = []

        for line in lines[:max_lines]:
            stripped = line.rstrip()
            if stripped.startswith("```"):
                if code_block:
                    code_block = False
                    try:
                        syntax = Syntax(
                            "\n".join(code_buffer), code_lang or "text", theme="monokai"
                        )
                        c.print(syntax)
                    except Exception:
                        for cl in code_buffer:
                            c.print(cl)
                    code_buffer = []
                    code_lang = ""
                else:
                    code_block = True
                    code_lang = stripped[3:].strip()
                continue
            if code_block:
                code_buffer.append(stripped)
                continue

            display_lines.append(stripped)

        if display_lines:
            rich_md = RichMarkdown("\n".join(display_lines))
            c.print(rich_md)

        if len(lines) > max_lines:
            c.print(f"\n[dim]... ({len(lines) - max_lines} more lines)[/]")

        return buf.getvalue()
