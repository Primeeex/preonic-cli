"""Higher-level document processing service — PDF, template-based rendering, reports."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from preonic.exceptions import CommandError

__all__ = [
    "DocumentService",
]


class DocumentService:
    """Generate documents from Markdown content in various formats with optional templates."""

    @staticmethod
    def generate_document(
        output: str | Path,
        text: str | None = None,
        *,
        file: str | Path | None = None,
        fmt: str = "html",
        template: str | None = None,
    ) -> Path:
        from preonic.services.markdown_service import MarkdownService
        from preonic.services.template_service import TemplateService

        content = MarkdownService._get_markdown_content(
            Path(file) if file else None, text
        )

        if template:
            result = TemplateService.render(template, {"content": content})
        else:
            if fmt == "html":
                result = MarkdownService.convert_to_html(text=content)
            elif fmt == "pdf":
                out = MarkdownService.convert_to_pdf(output, text=content)
                return out
            elif fmt == "docx":
                out = MarkdownService.convert_to_docx(output, text=content)
                return out
            elif fmt == "text":
                result = MarkdownService.convert_to_text(text=content)
            else:
                raise CommandError(f"Unsupported format: {fmt}")

        out_path = Path(output)
        out_path.write_text(result, encoding="utf-8")
        return out_path

    @staticmethod
    def get_statistics(
        text: str | None = None,
        *,
        file: str | Path | None = None,
    ) -> dict[str, Any]:
        from preonic.services.markdown_service import MarkdownService

        return MarkdownService.get_metadata(text, file=file)
