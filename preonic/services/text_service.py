"""Text manipulation service."""

from __future__ import annotations

import re

__all__ = [
    "TextService",
]


class TextService:
    """Transform, analyze, and manipulate text."""

    @staticmethod
    def count(text: str) -> dict[str, int]:
        """Count characters, words, lines, and bytes."""
        return {
            "characters": len(text),
            "characters_no_spaces": len(text.replace(" ", "").replace("\n", "")),
            "words": len(text.split()) if text.strip() else 0,
            "lines": text.count("\n") + 1 if text else 0,
            "bytes": len(text.encode("utf-8")),
        }

    @staticmethod
    def sort_lines(
        text: str,
        *,
        reverse: bool = False,
        unique: bool = False,
        ignore_case: bool = False,
    ) -> str:
        """Sort lines of text."""
        lines = text.splitlines(keepends=False)
        key_fn = str.lower if ignore_case else None
        lines = sorted(lines, key=key_fn, reverse=reverse)
        if unique:
            seen: set[str] = set()
            deduped: list[str] = []
            for line in lines:
                comp = line.lower() if ignore_case else line
                if comp not in seen:
                    seen.add(comp)
                    deduped.append(line)
            lines = deduped
        return "\n".join(lines) + ("\n" if text.endswith("\n") else "")

    @staticmethod
    def unique_lines(text: str, *, ignore_case: bool = False) -> str:
        """Remove duplicate lines, preserving first occurrence order."""
        lines = text.splitlines(keepends=False)
        seen: set[str] = set()
        result: list[str] = []
        for line in lines:
            comp = line.lower() if ignore_case else line
            if comp not in seen:
                seen.add(comp)
                result.append(line)
        return "\n".join(result) + ("\n" if text.endswith("\n") else "")

    @staticmethod
    def clean(text: str) -> str:
        """Normalize whitespace: collapse multiple spaces, strip leading/trailing."""
        text = re.sub(r"[ \t]+", " ", text)
        text = text.strip()
        text = re.sub(r"\n\s*\n", "\n\n", text)
        return text

    @staticmethod
    def lower(text: str) -> str:
        return text.lower()

    @staticmethod
    def upper(text: str) -> str:
        return text.upper()

    @staticmethod
    def title(text: str) -> str:
        return text.title()

    @staticmethod
    def camel(text: str) -> str:
        """Convert text to camelCase."""
        words = re.split(r"[\s_-]+", text.strip())
        if not words:
            return ""
        result = words[0].lower()
        for w in words[1:]:
            result += w.capitalize()
        return result

    @staticmethod
    def snake(text: str) -> str:
        """Convert text to snake_case."""
        text = re.sub(r"([A-Z])", r"_\1", text)
        text = re.sub(r"[\s-]+", "_", text)
        text = text.strip("_").lower()
        return re.sub(r"_+", "_", text)

    @staticmethod
    def kebab(text: str) -> str:
        """Convert text to kebab-case."""
        text = re.sub(r"([A-Z])", r"-\1", text)
        text = re.sub(r"[\s_]+", "-", text)
        text = text.strip("-").lower()
        return re.sub(r"-+", "-", text)

    @staticmethod
    def reverse(text: str) -> str:
        """Reverse the text."""
        return text[::-1]

    @staticmethod
    def trim(text: str) -> str:
        """Strip leading and trailing whitespace."""
        return text.strip()

    @staticmethod
    def dedupe_lines(text: str) -> str:
        """Remove consecutive duplicate lines."""
        lines = text.splitlines(keepends=False)
        result: list[str] = []
        for line in lines:
            if not result or line != result[-1]:
                result.append(line)
        return "\n".join(result) + ("\n" if text.endswith("\n") else "")
