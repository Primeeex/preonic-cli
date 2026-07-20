"""Tests for TemplateService."""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from preonic.exceptions import CommandError
from preonic.services.template_service import TemplateService

if TYPE_CHECKING:
    from pathlib import Path


_SAVED_TEMPLATES: dict[str, str] = {}


def setup_module() -> None:
    _SAVED_TEMPLATES.update(TemplateService._templates)


def teardown_module() -> None:
    TemplateService._templates.clear()
    TemplateService._templates.update(_SAVED_TEMPLATES)


class TestTemplateService:
    def test_render_default(self) -> None:
        result = TemplateService.render("default", {"content": "<p>Hello</p>"})
        assert "<p>Hello</p>" in result
        assert "<html" in result

    def test_render_with_title(self) -> None:
        result = TemplateService.render("default", {"content": "<p>Hi</p>", "title": "My Doc"})
        assert "My Doc" in result

    def test_render_unknown_template(self) -> None:
        with pytest.raises(CommandError, match="Unknown template"):
            TemplateService.render("nonexistent", {})

    def test_register_and_render(self) -> None:
        TemplateService.register_template("simple", "{{ content }}")
        result = TemplateService.render("simple", {"content": "hello"})
        assert result == "hello"

    def test_list_templates(self) -> None:
        templates = TemplateService.list_templates()
        assert "default" in templates

    def test_load_template_file(self, tmp_path: Path) -> None:
        p = tmp_path / "custom.html"
        p.write_text("Custom: {{ content }}", encoding="utf-8")
        TemplateService.load_template_file("custom", p)
        result = TemplateService.render("custom", {"content": "test"})
        assert result == "Custom: test"

    def test_load_template_file_not_found(self, tmp_path: Path) -> None:
        with pytest.raises(CommandError, match="Template file not found"):
            TemplateService.load_template_file("bad", tmp_path / "nope.html")
