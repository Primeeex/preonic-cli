from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from preonic.exceptions import CommandError
from preonic.services.markdown_service import MarkdownService

if TYPE_CHECKING:
    from pathlib import Path


_SAMPLE_MD = """# Hello

This is **bold** and *italic*.

- item 1
- item 2

## Code

```python
print("hello")
```

[Link text](https://example.com)
"""

_SAMPLE_MD_FRONT_MATTER = """---
title: Test
author: Preonic
---

# Content

Body text here.
"""


class TestMarkdownServiceConvertToHtml:
    def test_basic_conversion(self) -> None:
        result = MarkdownService.convert_to_html(text="# Hello")
        assert "<h1" in result

    def test_with_file(self, tmp_path: Path) -> None:
        p = tmp_path / "test.md"
        p.write_text("# File", encoding="utf-8")
        result = MarkdownService.convert_to_html(file=str(p))
        assert "<h1" in result

    def test_no_input(self) -> None:
        with pytest.raises(CommandError, match="No input provided"):
            MarkdownService.convert_to_html()

    def test_bold_and_italic(self) -> None:
        result = MarkdownService.convert_to_html(text=_SAMPLE_MD)
        assert "<strong>bold</strong>" in result or "<strong>" in result
        assert "<em>italic</em>" in result or "<em>" in result or "<i>" in result

    def test_code_block(self) -> None:
        result = MarkdownService.convert_to_html(text=_SAMPLE_MD)
        assert "<code>" in result or "<pre>" in result

    def test_table_extensions(self) -> None:
        md = "| A | B |\n|---|---|\n| 1 | 2 |"
        result = MarkdownService.convert_to_html(text=md)
        assert "<table>" in result or "<th>" in result


class TestMarkdownServiceConvertToText:
    def test_basic(self) -> None:
        result = MarkdownService.convert_to_text(text="# Hello\n\nWorld")
        assert "Hello" in result
        assert "World" in result

    def test_strips_html_tags(self) -> None:
        result = MarkdownService.convert_to_text(text="**bold** and *italic*")
        assert "bold" in result
        assert "italic" in result
        # Should not contain HTML tags
        assert "<strong>" not in result

    def test_with_file(self, tmp_path: Path) -> None:
        p = tmp_path / "test.md"
        p.write_text("# Hello", encoding="utf-8")
        result = MarkdownService.convert_to_text(file=str(p))
        assert "Hello" in result

    def test_no_input(self) -> None:
        with pytest.raises(CommandError, match="No input provided"):
            MarkdownService.convert_to_text()


class TestMarkdownServiceConvertToDocx:
    def test_basic(self, tmp_path: Path) -> None:
        out = tmp_path / "output.docx"
        result = MarkdownService.convert_to_docx(output=out, text="# Hello\n\nWorld")
        assert result == out
        assert out.exists()
        assert out.stat().st_size > 0

    def test_with_file(self, tmp_path: Path) -> None:
        p = tmp_path / "test.md"
        p.write_text("# File content", encoding="utf-8")
        out = tmp_path / "file.docx"
        result = MarkdownService.convert_to_docx(output=out, file=str(p))
        assert result.exists()

    def test_no_input(self, tmp_path: Path) -> None:
        with pytest.raises(CommandError, match="No input provided"):
            MarkdownService.convert_to_docx(output=tmp_path / "out.docx")


class TestMarkdownServiceGetMetadata:
    def test_basic_metadata(self) -> None:
        data = MarkdownService.get_metadata(text=_SAMPLE_MD)
        assert data["has_front_matter"] is False
        assert data["headings"] == 2  # # Hello, ## Code
        assert data["links"] == 1
        assert data["code_blocks"] == 1
        assert data["word_count"] > 0
        assert data["character_count"] > 0
        assert data["line_count"] > 0

    def test_with_front_matter(self) -> None:
        data = MarkdownService.get_metadata(text=_SAMPLE_MD_FRONT_MATTER)
        assert data["has_front_matter"] is True
        assert data["front_matter"]["title"] == "Test"
        assert data["front_matter"]["author"] == "Preonic"

    def test_empty_content(self) -> None:
        data = MarkdownService.get_metadata(text="")
        assert data["has_front_matter"] is False
        assert data["headings"] == 0
        assert data["links"] == 0
        assert data["code_blocks"] == 0
        assert data["word_count"] == 0
        assert data["character_count"] == 0
        assert data["line_count"] == 1

    def test_with_file(self, tmp_path: Path) -> None:
        p = tmp_path / "test.md"
        p.write_text("# Just a title", encoding="utf-8")
        data = MarkdownService.get_metadata(file=str(p))
        assert data["headings"] == 1
        assert data["word_count"] == 4  # "# Just a title" -> words: "#", "Just", "a", "title"

    def test_link_count(self) -> None:
        md = "[Google](https://google.com) and [GitHub](https://github.com)"
        data = MarkdownService.get_metadata(text=md)
        assert data["links"] == 2

    def test_code_block_count(self) -> None:
        md = "```\na\n```\n\n```\nb\n```"
        data = MarkdownService.get_metadata(text=md)
        assert data["code_blocks"] == 2


class TestMarkdownServicePreview:
    def test_preview_fewer_lines(self) -> None:
        text = "line1\nline2"
        result = MarkdownService.preview(text=text, lines=10)
        assert result == "line1\nline2"
        assert not result.endswith("...")

    def test_preview_truncates(self) -> None:
        text = "\n".join(f"line{i}" for i in range(20))
        result = MarkdownService.preview(text=text, lines=3)
        lines = result.split("\n")
        assert len(lines) == 4  # 3 lines + "..."
        assert result.endswith("...")

    def test_preview_custom_lines(self) -> None:
        text = "\n".join(f"line{i}" for i in range(10))
        result = MarkdownService.preview(text=text, lines=5)
        assert result.count("\n") == 5  # 5 lines -> 4 newlines + 1 for trailing "..."

    def test_preview_with_file(self, tmp_path: Path) -> None:
        p = tmp_path / "test.md"
        p.write_text("file content\nsecond line", encoding="utf-8")
        result = MarkdownService.preview(file=str(p))
        assert "file content" in result


class TestMarkdownServiceConvertToPdf:
    def test_basic(self, tmp_path: Path) -> None:
        out = tmp_path / "output.pdf"
        result = MarkdownService.convert_to_pdf(output=out, text="# Hello\n\nWorld")
        assert result == out
        assert out.exists()
        assert out.stat().st_size > 0

    def test_with_file(self, tmp_path: Path) -> None:
        p = tmp_path / "test.md"
        p.write_text("# File content", encoding="utf-8")
        out = tmp_path / "test.pdf"
        result = MarkdownService.convert_to_pdf(output=out, file=str(p))
        assert result.exists()

    def test_no_input(self, tmp_path: Path) -> None:
        with pytest.raises(CommandError, match="No input provided"):
            MarkdownService.convert_to_pdf(output=tmp_path / "out.pdf")


class TestMarkdownServiceRenderPreview:
    def test_render_basic(self) -> None:
        result = MarkdownService.render_preview(text="# Hello\n\nWorld")
        assert "Hello" in result

    def test_render_code_block(self) -> None:
        md = '```python\nprint("hello")\n```'
        result = MarkdownService.render_preview(text=md)
        # Should render syntax highlighted code
        assert "hello" in result or "print" in result

    def test_render_with_file(self, tmp_path: Path) -> None:
        p = tmp_path / "test.md"
        p.write_text("# File content", encoding="utf-8")
        result = MarkdownService.render_preview(file=str(p))
        assert "File" in result


class TestMarkdownServiceReadingTime:
    def test_reading_time_in_metadata(self) -> None:
        md = "word " * 400  # 400 words
        data = MarkdownService.get_metadata(text=md)
        assert "reading_time_minutes" in data
        assert data["reading_time_minutes"] >= 1  # 400 / 200 = 2 min

    def test_reading_time_empty(self) -> None:
        data = MarkdownService.get_metadata(text="")
        assert data["reading_time_minutes"] == 0

    def test_reading_time_short(self) -> None:
        md = "Hello world"
        data = MarkdownService.get_metadata(text=md)
        assert data["reading_time_minutes"] >= 1  # minimum 1 minute
