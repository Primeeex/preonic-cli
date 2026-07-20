"""Tests for ImageConversionService."""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from preonic.exceptions import CommandError
from preonic.services.image_conversion_service import ImageConversionService

if TYPE_CHECKING:
    from pathlib import Path


def _create_test_image(path: Path, size: tuple[int, int] = (100, 100)) -> None:
    from PIL import Image

    img = Image.new("RGB", size, color="red")
    img.save(path, "PNG")


class TestImageConversionService:
    def test_convert_directory(self, tmp_path: Path) -> None:
        src = tmp_path / "src"
        dst = tmp_path / "dst"
        src.mkdir()
        dst.mkdir()
        _create_test_image(src / "a.png")
        _create_test_image(src / "b.png")
        results = ImageConversionService.convert_directory(src, dst, "jpg", overwrite=True)
        assert len(results) == 2
        assert all(r["format"] == "jpg" for r in results)
        assert (dst / "a.jpg").exists()
        assert (dst / "b.jpg").exists()

    def test_convert_directory_not_found(self, tmp_path: Path) -> None:
        with pytest.raises(CommandError, match="Not a directory"):
            ImageConversionService.convert_directory(
                tmp_path / "nonexistent", tmp_path / "out", "jpg"
            )

    def test_convert_directory_empty(self, tmp_path: Path) -> None:
        src = tmp_path / "empty_src"
        dst = tmp_path / "empty_dst"
        src.mkdir()
        results = ImageConversionService.convert_directory(src, dst, "jpg")
        assert results == []

    def test_convert_with_profile_web(self, tmp_path: Path) -> None:
        p = tmp_path / "input.png"
        _create_test_image(p, (2000, 1500))
        results = ImageConversionService.convert_with_profile([p], "web", overwrite=True)
        assert len(results) == 1
        assert results[0].get("format") == "webp" or "error" not in results[0]

    def test_convert_with_profile_thumbnail(self, tmp_path: Path) -> None:
        p = tmp_path / "input.png"
        _create_test_image(p, (500, 500))
        results = ImageConversionService.convert_with_profile([p], "thumbnail", overwrite=True)
        assert len(results) == 1
        assert results[0].get("format") == "jpg" or "error" not in results[0]

    def test_convert_with_profile_unknown(self) -> None:
        with pytest.raises(CommandError, match="Unknown profile"):
            ImageConversionService.convert_with_profile([], "unknown")

    def test_available_profiles(self) -> None:
        profiles = ImageConversionService.available_profiles()
        assert "web" in profiles
        assert "thumbnail" in profiles
        assert "high" in profiles
        assert "archive" in profiles
