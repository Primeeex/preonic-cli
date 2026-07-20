"""Markdown conversion and analysis service."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

from preonic.exceptions import CommandError

__all__ = [
    "MarkdownService",
]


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

        return {
            "has_front_matter": bool(front_matter),
            "front_matter": front_matter,
            "headings": heading_count,
            "links": link_count,
            "code_blocks": code_block_count,
            "word_count": word_count,
            "character_count": len(content),
            "line_count": len(lines),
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
