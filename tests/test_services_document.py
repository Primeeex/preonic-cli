"""Tests for DocumentService."""

from __future__ import annotations

from typing import TYPE_CHECKING

from preonic.services.document_service import DocumentService

if TYPE_CHECKING:
    from pathlib import Path


class TestDocumentService:
    def test_generate_html(self, tmp_path: Path) -> None:
        out = tmp_path / "out.html"
        result = DocumentService.generate_document(out, text="# Hello\n\nWorld", fmt="html")
        assert result == out
        assert out.exists()
        content = out.read_text(encoding="utf-8")
        assert "<h1" in content

    def test_generate_text(self, tmp_path: Path) -> None:
        out = tmp_path / "out.txt"
        result = DocumentService.generate_document(out, text="# Hello\n\nWorld", fmt="text")
        assert result == out
        assert out.exists()

    def test_generate_pdf(self, tmp_path: Path) -> None:
        out = tmp_path / "out.pdf"
        result = DocumentService.generate_document(out, text="# Hello\n\nWorld", fmt="pdf")
        assert result == out
        assert out.exists()
        assert out.stat().st_size > 0

    def test_generate_docx(self, tmp_path: Path) -> None:
        out = tmp_path / "out.docx"
        result = DocumentService.generate_document(out, text="# Hello\n\nWorld", fmt="docx")
        assert result == out
        assert out.exists()

    def test_generate_with_template(self, tmp_path: Path) -> None:
        out = tmp_path / "out.html"
        result = DocumentService.generate_document(
            out, text="<p>Body</p>", fmt="html", template="default"
        )
        assert result == out
        content = out.read_text(encoding="utf-8")
        assert "Body" in content
        assert "<html" in content

    def test_get_statistics(self) -> None:
        stats = DocumentService.get_statistics(text="# Hello\n\nWorld")
        assert stats["word_count"] > 0
        assert stats["headings"] == 1
