"""Template rendering service — simple variable substitution for document generation."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

from preonic.exceptions import CommandError

__all__ = [
    "TemplateService",
]

_DEFAULT_HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{{ title | default("Document") }}</title>
<style>
body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; max-width: 800px; margin: 0 auto; padding: 2em; line-height: 1.6; }}
code {{ background: #f4f4f4; padding: 2px 4px; border-radius: 3px; }}
pre {{ background: #f4f4f4; padding: 1em; border-radius: 5px; overflow-x: auto; }}
</style>
</head>
<body>
{{ content }}
</body>
</html>
"""


class TemplateService:
    """Render Markdown content through templates."""

    _templates: dict[str, str] = {
        "default": _DEFAULT_HTML_TEMPLATE,
    }

    @classmethod
    def register_template(cls, name: str, template_str: str) -> None:
        cls._templates[name] = template_str

    @classmethod
    def render(cls, template_name: str, context: dict[str, Any]) -> str:
        template_str = cls._templates.get(template_name)
        if template_str is None:
            raise CommandError(
                f"Unknown template: {template_name}. Available: {', '.join(sorted(cls._templates))}"
            )

        result = template_str
        for key, value in context.items():
            result = result.replace("{{ " + key + " }}", str(value))
            result = result.replace("{{ " + key + " | default", "{{ " + key + " | default")

        result = re.sub(r"\{\{\s*(\w+)\s*(?:\|\s*\w+(?:\s*\([^)]*\))?\s*)?\}\}", "", result)

        return result

    @classmethod
    def list_templates(cls) -> list[str]:
        return sorted(cls._templates)

    @classmethod
    def load_template_file(cls, name: str, path: Path) -> None:
        if not path.exists():
            raise CommandError(f"Template file not found: {path}")
        cls._templates[name] = path.read_text(encoding="utf-8")
