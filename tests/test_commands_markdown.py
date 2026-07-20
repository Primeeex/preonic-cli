from __future__ import annotations

from typing import TYPE_CHECKING

from preonic.cli import create_app

if TYPE_CHECKING:
    from pathlib import Path

    from typer.testing import CliRunner


_SAMPLE_MD = """# Hello

This is **bold** text.

- item 1
- item 2
"""


class TestMarkdownCommand:
    def test_help(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["markdown", "--help"])
        assert result.exit_code == 0

    def test_callback_no_subcommand(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["markdown"])
        assert result.exit_code == 0
        assert "preonic markdown --help" in result.output

    def test_convert_html_stdin(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["markdown", "convert", "-t", "html"], input=_SAMPLE_MD)
        assert result.exit_code == 0
        assert "Hello" in result.output

    def test_convert_html_with_file(self, runner: CliRunner, tmp_path: Path) -> None:
        p = tmp_path / "test.md"
        p.write_text("# Hello", encoding="utf-8")
        app = create_app()
        result = runner.invoke(app, ["markdown", "convert", "-f", str(p), "-t", "html"])
        assert result.exit_code == 0
        assert "Hello" in result.output

    def test_convert_html_to_output_file(self, runner: CliRunner, tmp_path: Path) -> None:
        p = tmp_path / "test.md"
        out = tmp_path / "out.html"
        p.write_text("# Hello", encoding="utf-8")
        app = create_app()
        result = runner.invoke(app, ["markdown", "convert", "-f", str(p), "-o", str(out)])
        assert result.exit_code == 0
        assert "written" in result.output
        assert out.exists()

    def test_convert_text(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["markdown", "convert", "-t", "text"], input=_SAMPLE_MD)
        assert result.exit_code == 0
        assert "Hello" in result.output

    def test_convert_text_to_output_file(self, runner: CliRunner, tmp_path: Path) -> None:
        p = tmp_path / "test.md"
        out = tmp_path / "out.txt"
        p.write_text("# Hi", encoding="utf-8")
        app = create_app()
        result = runner.invoke(
            app, ["markdown", "convert", "-f", str(p), "-t", "text", "-o", str(out)]
        )
        assert result.exit_code == 0
        assert out.exists()

    def test_convert_docx(self, runner: CliRunner, tmp_path: Path) -> None:
        p = tmp_path / "test.md"
        out = tmp_path / "out.docx"
        p.write_text("# Hello", encoding="utf-8")
        app = create_app()
        result = runner.invoke(
            app, ["markdown", "convert", "-f", str(p), "-t", "docx", "-o", str(out)]
        )
        assert result.exit_code == 0
        assert out.exists()

    def test_convert_pdf(self, runner: CliRunner, tmp_path: Path) -> None:
        app = create_app()
        result = runner.invoke(
            app,
            ["markdown", "convert", "-t", "pdf", "-o", str(tmp_path / "out.pdf")],
            input=_SAMPLE_MD,
        )
        assert result.exit_code == 0
        assert (tmp_path / "out.pdf").exists()

    def test_convert_unsupported_format(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["markdown", "convert", "-t", "doc"], input=_SAMPLE_MD)
        assert result.exit_code != 0

    def test_convert_no_input(self, runner: CliRunner) -> None:
        app = create_app()
        # CliRunner doesn't simulate a TTY, so stdin appears as pipe
        result = runner.invoke(app, ["markdown", "convert"], input="some text")
        # With piped input it should succeed
        assert result.exit_code == 0

    def test_preview(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["markdown", "preview"], input=_SAMPLE_MD)
        assert result.exit_code == 0
        assert "Hello" in result.output

    def test_preview_default_lines(self, runner: CliRunner, tmp_path: Path) -> None:
        p = tmp_path / "test.md"
        p.write_text("\n".join(f"line{i}" for i in range(20)), encoding="utf-8")
        app = create_app()
        result = runner.invoke(app, ["markdown", "preview", "-f", str(p)])
        assert result.exit_code == 0
        assert "..." in result.output

    def test_preview_custom_lines(self, runner: CliRunner, tmp_path: Path) -> None:
        p = tmp_path / "test.md"
        p.write_text("\n".join(f"line{i}" for i in range(5)), encoding="utf-8")
        app = create_app()
        result = runner.invoke(app, ["markdown", "preview", "-f", str(p), "-n", "3"])
        assert result.exit_code == 0

    def test_preview_json(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["--json", "markdown", "preview"], input=_SAMPLE_MD)
        assert result.exit_code == 0
        assert '"preview"' in result.output

    def test_preview_no_input(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["markdown", "preview"], input="line1\nline2")
        assert result.exit_code == 0

    def test_extract(self, runner: CliRunner, tmp_path: Path) -> None:
        p = tmp_path / "test.md"
        p.write_text("---\ntitle: Test\n---\n\n# Hello", encoding="utf-8")
        app = create_app()
        result = runner.invoke(app, ["markdown", "extract", str(p)])
        assert result.exit_code == 0
        assert "yes" in result.output
        assert "Test" in result.output

    def test_extract_json(self, runner: CliRunner, tmp_path: Path) -> None:
        p = tmp_path / "test.md"
        p.write_text("# Hello", encoding="utf-8")
        app = create_app()
        result = runner.invoke(app, ["--json", "markdown", "extract", str(p)])
        assert result.exit_code == 0
        assert '"has_front_matter"' in result.output

    def test_extract_not_found(self, runner: CliRunner, tmp_path: Path) -> None:
        app = create_app()
        result = runner.invoke(app, ["markdown", "extract", str(tmp_path / "nope.md")])
        assert result.exit_code != 0

    def test_info(self, runner: CliRunner, tmp_path: Path) -> None:
        p = tmp_path / "test.md"
        p.write_text("# Hello\n\nWorld", encoding="utf-8")
        app = create_app()
        result = runner.invoke(app, ["markdown", "info", str(p)])
        assert result.exit_code == 0
        assert "Word count" in result.output

    def test_info_json(self, runner: CliRunner, tmp_path: Path) -> None:
        p = tmp_path / "test.md"
        p.write_text("# Hello", encoding="utf-8")
        app = create_app()
        result = runner.invoke(app, ["--json", "markdown", "info", str(p)])
        assert result.exit_code == 0
        assert '"word_count"' in result.output
        assert '"headings"' in result.output

    def test_info_not_found(self, runner: CliRunner, tmp_path: Path) -> None:
        app = create_app()
        result = runner.invoke(app, ["markdown", "info", str(tmp_path / "nope.md")])
        assert result.exit_code != 0
