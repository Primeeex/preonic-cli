from __future__ import annotations

from preonic.services.text_service import TextService


class TestTextServiceCount:
    def test_count_basic(self) -> None:
        result = TextService.count("hello world")
        assert result["characters"] == 11
        assert result["words"] == 2
        assert result["lines"] == 1
        assert result["bytes"] == 11

    def test_count_empty(self) -> None:
        result = TextService.count("")
        assert result["words"] == 0
        assert result["lines"] == 0

    def test_count_multi_line(self) -> None:
        result = TextService.count("line1\nline2\nline3")
        assert result["lines"] == 3
        assert result["words"] == 3


class TestTextServiceSortLines:
    def test_sort_ascending(self) -> None:
        result = TextService.sort_lines("c\nb\na")
        assert result == "a\nb\nc"

    def test_sort_reverse(self) -> None:
        result = TextService.sort_lines("a\nb\nc", reverse=True)
        assert result == "c\nb\na"

    def test_sort_unique(self) -> None:
        result = TextService.sort_lines("b\na\nb\na", unique=True)
        assert result == "a\nb"

    def test_sort_ignore_case(self) -> None:
        result = TextService.sort_lines("B\na\nC", ignore_case=True)
        assert result == "a\nB\nC"

    def test_preserve_trailing_newline(self) -> None:
        result = TextService.sort_lines("c\nb\na\n")
        assert result.endswith("\n")


class TestTextServiceUniqueLines:
    def test_unique_basic(self) -> None:
        result = TextService.unique_lines("a\nb\na\nc")
        assert result == "a\nb\nc"

    def test_unique_ignore_case(self) -> None:
        result = TextService.unique_lines("A\nb\na", ignore_case=True)
        assert result == "A\nb"

    def test_unique_preserves_order(self) -> None:
        result = TextService.unique_lines("c\nb\na\nb\nc")
        assert result == "c\nb\na"


class TestTextServiceClean:
    def test_collapse_spaces(self) -> None:
        result = TextService.clean("hello    world")
        assert result == "hello world"

    def test_strip_whitespace(self) -> None:
        result = TextService.clean("  hello  ")
        assert result == "hello"

    def test_collapse_blank_lines(self) -> None:
        result = TextService.clean("a\n\n\n\nb")
        assert result == "a\n\nb"


class TestTextServiceCase:
    def test_lower(self) -> None:
        assert TextService.lower("Hello World") == "hello world"

    def test_upper(self) -> None:
        assert TextService.upper("Hello World") == "HELLO WORLD"

    def test_title(self) -> None:
        assert TextService.title("hello world") == "Hello World"


class TestTextServiceCamel:
    def test_camel_basic(self) -> None:
        assert TextService.camel("hello world") == "helloWorld"

    def test_camel_snake_input(self) -> None:
        assert TextService.camel("hello_world") == "helloWorld"

    def test_camel_kebab_input(self) -> None:
        assert TextService.camel("hello-world") == "helloWorld"

    def test_camel_empty(self) -> None:
        assert TextService.camel("") == ""


class TestTextServiceSnake:
    def test_snake_basic(self) -> None:
        assert TextService.snake("helloWorld") == "hello_world"

    def test_snake_spaces(self) -> None:
        assert TextService.snake("hello world") == "hello_world"

    def test_snake_kebab(self) -> None:
        assert TextService.snake("hello-world") == "hello_world"


class TestTextServiceKebab:
    def test_kebab_basic(self) -> None:
        assert TextService.kebab("helloWorld") == "hello-world"

    def test_kebab_spaces(self) -> None:
        assert TextService.kebab("hello world") == "hello-world"

    def test_kebab_snake(self) -> None:
        assert TextService.kebab("hello_world") == "hello-world"


class TestTextServiceReverse:
    def test_reverse_string(self) -> None:
        assert TextService.reverse("hello") == "olleh"

    def test_reverse_palindrome(self) -> None:
        assert TextService.reverse("racecar") == "racecar"


class TestTextServiceTrim:
    def test_trim_whitespace(self) -> None:
        assert TextService.trim("  hello  ") == "hello"

    def test_trim_no_change(self) -> None:
        assert TextService.trim("hello") == "hello"


class TestTextServiceDedupeLines:
    def test_dedupe_consecutive(self) -> None:
        result = TextService.dedupe_lines("a\na\nb\nb\nc")
        assert result == "a\nb\nc"

    def test_keeps_non_consecutive(self) -> None:
        result = TextService.dedupe_lines("a\nb\na")
        assert result == "a\nb\na"

    def test_dedupe_preserves_trailing_newline(self) -> None:
        result = TextService.dedupe_lines("a\na\nb\n")
        assert result == "a\nb\n"
