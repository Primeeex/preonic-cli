from __future__ import annotations

from preonic.services.password import PasswordService


class TestPasswordServiceGenerate:
    def test_default_generation(self) -> None:
        passwords = PasswordService.generate()
        assert len(passwords) == 1
        assert len(passwords[0]) == 20

    def test_multiple_passwords(self) -> None:
        passwords = PasswordService.generate(count=5)
        assert len(passwords) == 5
        assert len(set(passwords)) == 5

    def test_no_numbers(self) -> None:
        passwords = PasswordService.generate(numbers=False, symbols=False, uppercase=False)
        assert passwords[0].islower()

    def test_exclude_ambiguous(self) -> None:
        passwords = PasswordService.generate(exclude_ambiguous=True)
        for c in "O0I1l|":
            assert c not in passwords[0]

    def test_min_count(self) -> None:
        passwords = PasswordService.generate(count=0)
        assert len(passwords) == 1

    def test_no_charset_fallback(self) -> None:
        passwords = PasswordService.generate(
            length=10, numbers=False, symbols=False, uppercase=False, lowercase=False
        )
        assert len(passwords[0]) == 10


class TestPasswordServicePronounceable:
    def test_generates_string(self) -> None:
        pwd = PasswordService.generate_pronounceable(length=12)
        assert len(pwd) >= 12
        assert isinstance(pwd, str)

    def test_capitalize(self) -> None:
        pwd = PasswordService.generate_pronounceable(capitalize=True)
        assert pwd[0].isupper()

    def test_add_digit(self) -> None:
        pwd = PasswordService.generate_pronounceable(add_digit=True)
        assert pwd[-1].isdigit()

    def test_no_capitalize(self) -> None:
        pwd = PasswordService.generate_pronounceable(capitalize=False)
        assert pwd[0].islower()


class TestPasswordServiceDiceware:
    def test_generates_phrase(self) -> None:
        phrase = PasswordService.generate_diceware(word_count=4)
        parts = phrase.split("-")
        assert len(parts) == 4

    def test_different_separator(self) -> None:
        phrase = PasswordService.generate_diceware(separator=".")
        assert "." in phrase

    def test_capitalize(self) -> None:
        phrase = PasswordService.generate_diceware(capitalize=True)
        for word in phrase.split("-"):
            assert word[0].isupper()

    def test_add_number(self) -> None:
        phrase = PasswordService.generate_diceware(add_number=True)
        assert phrase[-1].isdigit()


class TestPasswordServiceStrength:
    def test_very_weak(self) -> None:
        result = PasswordService.strength("ab")
        assert result["score"] <= 20
        assert result["label"] in ("very weak", "weak")

    def test_strong_password(self) -> None:
        result = PasswordService.strength("CorrectHorseBatteryStaple99!")
        assert result["score"] >= 60
        assert result["label"] in ("strong", "very strong")

    def test_score_ranges(self) -> None:
        weak = PasswordService.strength("short")
        assert weak["score"] < 40

        strong = PasswordService.strength("MyP@ssw0rdIsVeryStr0ng!")
        assert strong["score"] >= 60

    def test_feedback(self) -> None:
        result = PasswordService.strength("abc")
        assert len(result["feedback"]) >= 1


class TestPasswordServiceEntropy:
    def test_empty_password(self) -> None:
        assert PasswordService.entropy("") == 0.0

    def test_single_char(self) -> None:
        ent = PasswordService.entropy("a")
        assert ent >= 0

    def test_longer_password(self) -> None:
        ent = PasswordService.entropy("hello world!")
        assert ent > 20

    def test_deterministic(self) -> None:
        assert PasswordService.entropy("test") == PasswordService.entropy("test")


class TestPasswordServiceCheck:
    def test_valid_password(self) -> None:
        result = PasswordService.check("MyStr0ng!P@ss")
        assert result["valid"] is True

    def test_too_short(self) -> None:
        result = PasswordService.check("Ab1!", min_length=8)
        assert result["valid"] is False
        assert len(result["issues"]) >= 1

    def test_common_pattern(self) -> None:
        result = PasswordService.check("password1!")
        assert result["valid"] is False
        assert any("common" in i.lower() for i in result["issues"])

    def test_only_digits(self) -> None:
        result = PasswordService.check("12345678")
        assert result["valid"] is False

    def test_only_letters(self) -> None:
        result = PasswordService.check("abcdefgh")
        assert result["valid"] is False

    def test_result_has_score(self) -> None:
        result = PasswordService.check("MyStr0ng!P@ss")
        assert "score" in result
        assert "label" in result["score"]


class TestPasswordServiceCopy:
    def test_copy_to_clipboard(self) -> None:
        result = PasswordService.copy_to_clipboard("test")
        assert isinstance(result, bool)
