from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from preonic.exceptions import CommandError
from preonic.services.image_service import ImageService

if TYPE_CHECKING:
    from pathlib import Path


def _create_test_image(path: Path, size: tuple[int, int] = (100, 100)) -> None:
    """Create a minimal valid PNG image for testing."""
    from PIL import Image

    img = Image.new("RGB", size, color="red")
    img.save(path, "PNG")


def _create_test_image_with_exif(path: Path) -> None:
    """Create a PNG with embedded EXIF-like metadata using Pillow info."""
    from PIL import Image

    img = Image.new("RGB", (50, 50), color="blue")
    img.save(path, "PNG")


class TestImageServiceInfo:
    def test_info_basic(self, tmp_path: Path) -> None:
        p = tmp_path / "test.png"
        _create_test_image(p)
        info = ImageService.info(p)
        assert info["path"] == str(p)
        assert info["format"] == "PNG"
        assert info["width"] == 100
        assert info["height"] == 100
        assert info["size_bytes"] > 0
        assert info["aspect_ratio"] == 1.0

    def test_info_file_not_found(self, tmp_path: Path) -> None:
        with pytest.raises(CommandError, match="File not found"):
            ImageService.info(tmp_path / "nonexistent.png")

    def test_info_small_image(self, tmp_path: Path) -> None:
        p = tmp_path / "small.png"
        _create_test_image(p, (10, 5))
        info = ImageService.info(p)
        assert info["width"] == 10
        assert info["height"] == 5
        assert info["aspect_ratio"] == 2.0


class TestImageServiceCompress:
    def test_compress(self, tmp_path: Path) -> None:
        p = tmp_path / "input.png"
        _create_test_image(p, (200, 200))
        result = ImageService.compress(p, quality=50)
        assert result["path"] == str(p)
        assert result["original_size"] > 0
        assert result["compressed_size"] > 0
        assert "savings_percent" in result

    def test_compress_with_max_dimensions(self, tmp_path: Path) -> None:
        p = tmp_path / "large.png"
        _create_test_image(p, (500, 500))
        result = ImageService.compress(p, max_width=100, max_height=100)
        # The thumbnail should resize, but we can't easily check exact dimensions
        assert result["width"] <= 100
        assert result["height"] <= 100

    def test_compress_output_path(self, tmp_path: Path) -> None:
        p = tmp_path / "input.png"
        out = tmp_path / "compressed.png"
        _create_test_image(p)
        result = ImageService.compress(p, output=out)
        assert result["path"] == str(out)
        assert out.exists()

    def test_compress_overwrite(self, tmp_path: Path) -> None:
        p = tmp_path / "input.png"
        out = tmp_path / "target.png"
        out.write_text("dummy", encoding="utf-8")
        _create_test_image(p)
        with pytest.raises(CommandError, match="Output exists"):
            ImageService.compress(p, output=out)

    def test_compress_overwrite_flag(self, tmp_path: Path) -> None:
        p = tmp_path / "input.png"
        out = tmp_path / "target.png"
        out.write_text("dummy", encoding="utf-8")
        _create_test_image(p)
        result = ImageService.compress(p, output=out, overwrite=True)
        assert result["path"] == str(out)

    def test_compress_file_not_found(self, tmp_path: Path) -> None:
        with pytest.raises(CommandError, match="File not found"):
            ImageService.compress(tmp_path / "nonexistent.png")


class TestImageServiceConvert:
    def test_convert_png_to_jpg(self, tmp_path: Path) -> None:
        p = tmp_path / "input.png"
        out = tmp_path / "output.jpg"
        _create_test_image(p)
        result = ImageService.convert(p, out)
        assert result["path"] == str(out)
        assert result["format"] == "jpg"
        assert out.exists()

    def test_convert_jpg_to_png(self, tmp_path: Path) -> None:
        p = tmp_path / "input.jpg"
        out = tmp_path / "output.png"
        _create_test_image(p)
        result = ImageService.convert(p, out)
        assert result["format"] == "png"

    def test_convert_unsupported_format(self, tmp_path: Path) -> None:
        p = tmp_path / "input.png"
        out = tmp_path / "output.bmp"
        _create_test_image(p)
        with pytest.raises(CommandError, match="Unsupported format"):
            ImageService.convert(p, out)

    def test_convert_no_overwrite(self, tmp_path: Path) -> None:
        p = tmp_path / "input.png"
        out = tmp_path / "output.png"
        out.write_text("dummy", encoding="utf-8")
        _create_test_image(p)
        with pytest.raises(CommandError, match="Output exists"):
            ImageService.convert(p, out)

    def test_convert_file_not_found(self, tmp_path: Path) -> None:
        out = tmp_path / "out.png"
        with pytest.raises(CommandError, match="File not found"):
            ImageService.convert(tmp_path / "nonexistent.png", out)


class TestImageServiceMetadata:
    def test_metadata(self, tmp_path: Path) -> None:
        p = tmp_path / "test.png"
        _create_test_image(p)
        data = ImageService.metadata(p)
        assert data["path"] == str(p)
        assert data["format"] == "PNG"

    def test_metadata_file_not_found(self, tmp_path: Path) -> None:
        with pytest.raises(CommandError, match="File not found"):
            ImageService.metadata(tmp_path / "nonexistent.png")


class TestImageServiceBatch:
    def test_batch_compress(self, tmp_path: Path) -> None:
        p1 = tmp_path / "a.png"
        p2 = tmp_path / "b.png"
        _create_test_image(p1, (50, 50))
        _create_test_image(p2, (60, 60))
        results = ImageService.batch([p1, p2])
        assert len(results) == 2
        assert all(r["status"] == "compressed" for r in results)

    def test_batch_convert(self, tmp_path: Path) -> None:
        p1 = tmp_path / "a.png"
        p2 = tmp_path / "b.png"
        _create_test_image(p1, (50, 50))
        _create_test_image(p2, (60, 60))
        results = ImageService.batch([p1, p2], convert_to="jpg", overwrite=True)
        assert len(results) == 2
        assert all(r["status"] == "converted" for r in results)
        assert all(r["format"] == "jpg" for r in results)

    def test_batch_file_not_found(self, tmp_path: Path) -> None:
        p = tmp_path / "input.png"
        _create_test_image(p)
        results = ImageService.batch([p, tmp_path / "missing.png"])
        assert len(results) == 2
        assert "error" not in results[0]
        assert results[1]["error"] == "File not found"

    def test_batch_output_dir(self, tmp_path: Path) -> None:
        p = tmp_path / "a.png"
        out_dir = tmp_path / "converted"
        out_dir.mkdir()
        _create_test_image(p)
        results = ImageService.batch([p], output_dir=out_dir)
        assert len(results) == 1
        assert out_dir / "a.png" in [type(p)(r["path"]) for r in results]

    @staticmethod
    def test_supported_formats() -> None:
        fmts = ImageService.supported_formats()
        assert "png" in fmts
        assert "jpg" in fmts
        assert "jpeg" in fmts
        assert "webp" in fmts


class TestImageServiceResize:
    def test_resize_width(self, tmp_path: Path) -> None:
        p = tmp_path / "input.png"
        out = tmp_path / "resized.png"
        _create_test_image(p, (200, 100))
        result = ImageService.resize(p, out, width=100)
        assert result["new_width"] == 100
        assert result["new_height"] == 50  # maintains aspect ratio

    def test_resize_height(self, tmp_path: Path) -> None:
        p = tmp_path / "input.png"
        out = tmp_path / "resized.png"
        _create_test_image(p, (100, 200))
        result = ImageService.resize(p, out, height=100)
        assert result["new_height"] == 100
        assert result["new_width"] == 50

    def test_resize_percentage(self, tmp_path: Path) -> None:
        p = tmp_path / "input.png"
        out = tmp_path / "resized.png"
        _create_test_image(p, (200, 200))
        result = ImageService.resize(p, out, percentage=50)
        assert result["new_width"] == 100
        assert result["new_height"] == 100

    def test_resize_exact_dimensions(self, tmp_path: Path) -> None:
        p = tmp_path / "input.png"
        out = tmp_path / "resized.png"
        _create_test_image(p, (200, 200))
        result = ImageService.resize(p, out, width=150, height=100)
        assert result["new_width"] == 150
        assert result["new_height"] == 100

    def test_resize_max_dimensions(self, tmp_path: Path) -> None:
        p = tmp_path / "input.png"
        out = tmp_path / "resized.png"
        _create_test_image(p, (200, 100))
        result = ImageService.resize(p, out, max_width=100, max_height=80)
        assert result["new_width"] <= 100
        assert result["new_height"] <= 80

    def test_resize_file_not_found(self, tmp_path: Path) -> None:
        out = tmp_path / "out.png"
        with pytest.raises(CommandError, match="File not found"):
            ImageService.resize(tmp_path / "nonexistent.png", out, width=100)

    def test_resize_no_dimensions(self, tmp_path: Path) -> None:
        p = tmp_path / "input.png"
        out = tmp_path / "out.png"
        _create_test_image(p)
        with pytest.raises(CommandError, match="Specify dimensions"):
            ImageService.resize(p, out)

    def test_resize_overwrite_protection(self, tmp_path: Path) -> None:
        p = tmp_path / "input.png"
        out = tmp_path / "out.png"
        out.write_text("dummy", encoding="utf-8")
        _create_test_image(p)
        with pytest.raises(CommandError, match="Output exists"):
            ImageService.resize(p, out, width=50)


class TestImageServicePreserveMetadata:
    def test_preserve_metadata_default(self, tmp_path: Path) -> None:
        p = tmp_path / "input.png"
        _create_test_image(p)
        result = ImageService.compress(p, quality=50, preserve_metadata=True)
        assert result["metadata_preserved"] is True

    def test_compress_preserve_metadata_flag(self, tmp_path: Path) -> None:
        p = tmp_path / "input.png"
        _create_test_image(p)
        result = ImageService.compress(p, quality=50, preserve_metadata=False)
        assert result["metadata_preserved"] is False


class TestImageServiceDiscoverImages:
    def test_discover_images_flat(self, tmp_path: Path) -> None:
        (tmp_path / "a.png").write_text("dummy")
        (tmp_path / "b.jpg").write_text("dummy")
        (tmp_path / "c.txt").write_text("dummy")
        results = ImageService.discover_images(tmp_path)
        assert len(results) == 2
        assert all(p.suffix in (".png", ".jpg") for p in results)

    def test_discover_images_recursive(self, tmp_path: Path) -> None:
        sub = tmp_path / "sub"
        sub.mkdir()
        (tmp_path / "a.png").write_text("dummy")
        (sub / "b.png").write_text("dummy")
        results = ImageService.discover_images(tmp_path, recursive=False)
        assert len(results) == 1  # only top-level
        results_rec = ImageService.discover_images(tmp_path, recursive=True)
        assert len(results_rec) == 2  # including nested
