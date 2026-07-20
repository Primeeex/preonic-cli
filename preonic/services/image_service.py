"""Image manipulation service."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from preonic.exceptions import CommandError

if TYPE_CHECKING:
    from pathlib import Path

__all__ = [
    "ImageService",
]

_SUPPORTED_FORMATS = {"jpg", "jpeg", "png", "webp"}


class ImageService:
    """Compress, convert, and inspect images."""

    @staticmethod
    def _get_image(img: Any, path: Path) -> Any:
        if img is None:
            from PIL import Image

            return Image.open(path)
        return img

    @staticmethod
    def supported_formats() -> list[str]:
        return sorted(_SUPPORTED_FORMATS)

    @staticmethod
    def info(path: Path) -> dict[str, Any]:
        if not path.exists():
            raise CommandError(f"File not found: {path}")
        try:
            from PIL import Image
            from PIL.ExifTags import TAGS
        except ImportError:
            raise CommandError("Pillow is required. Install with: pip install Pillow") from None

        img = Image.open(path)
        info: dict[str, Any] = {
            "path": str(path),
            "format": img.format or "",
            "mode": img.mode,
            "width": img.width,
            "height": img.height,
            "size_bytes": path.stat().st_size,
            "aspect_ratio": round(img.width / img.height, 4) if img.height else 0,
        }
        exif_data: dict[str, Any] = {}
        if hasattr(img, "_getexif") and img._getexif():
            for tag_id, value in img._getexif().items():
                tag_name = TAGS.get(tag_id, tag_id)
                exif_data[str(tag_name)] = str(value)
        if exif_data:
            info["exif"] = exif_data
        img.close()
        return info

    @staticmethod
    def compress(
        path: Path,
        output: Path | None = None,
        *,
        quality: int = 85,
        max_width: int | None = None,
        max_height: int | None = None,
        overwrite: bool = False,
    ) -> dict[str, Any]:
        if not path.exists():
            raise CommandError(f"File not found: {path}")
        try:
            from PIL import Image
        except ImportError:
            raise CommandError("Pillow is required. Install with: pip install Pillow") from None

        out = output or path
        if out.exists() and not overwrite and out != path:
            raise CommandError(f"Output exists: {out}. Use --overwrite to replace.")

        img = Image.open(path)
        original_size = path.stat().st_size

        if max_width or max_height:
            resample = getattr(Image, "LANCZOS", getattr(Image, "Resampling", None)) or 3
            img.thumbnail((max_width or img.width, max_height or img.height), resample)  # type: ignore[arg-type]

        save_kwargs: dict[str, Any] = {"quality": quality, "optimize": True}
        ext = out.suffix.lower()
        if ext in (".jpg", ".jpeg"):
            save_kwargs["progressive"] = True
        elif ext == ".webp":
            pass
        if img.mode in ("RGBA", "P") and ext in (".jpg", ".jpeg"):
            img = img.convert("RGB")  # type: ignore[assignment]

        img.save(out, **save_kwargs)
        new_size = out.stat().st_size
        saved_width = img.width
        saved_height = img.height
        img.close()

        return {
            "path": str(out),
            "original_size": original_size,
            "compressed_size": new_size,
            "savings_bytes": original_size - new_size,
            "savings_percent": round((1 - new_size / original_size) * 100, 1)
            if original_size
            else 0,
            "width": saved_width,
            "height": saved_height,
        }

    @staticmethod
    def convert(
        path: Path,
        output: Path,
        *,
        quality: int = 90,
        overwrite: bool = False,
    ) -> dict[str, Any]:
        if not path.exists():
            raise CommandError(f"File not found: {path}")
        try:
            from PIL import Image
        except ImportError:
            raise CommandError("Pillow is required. Install with: pip install Pillow") from None

        ext = output.suffix.lower().lstrip(".")
        if ext not in _SUPPORTED_FORMATS:
            raise CommandError(
                f"Unsupported format: {ext}. Supported: {', '.join(sorted(_SUPPORTED_FORMATS))}"
            )

        if output.exists() and not overwrite:
            raise CommandError(f"Output exists: {output}. Use --overwrite to replace.")

        img = Image.open(path)
        save_kwargs: dict[str, Any] = {"quality": quality, "optimize": True}
        if ext in ("jpg", "jpeg"):
            save_kwargs["progressive"] = True
        if img.mode in ("RGBA", "P") and ext in ("jpg", "jpeg"):
            img = img.convert("RGB")  # type: ignore[assignment]

        img.save(output, **save_kwargs)
        new_size = output.stat().st_size
        img.close()

        return {
            "path": str(output),
            "format": ext,
            "size_bytes": new_size,
        }

    @staticmethod
    def metadata(path: Path) -> dict[str, Any]:
        return ImageService.info(path)

    @staticmethod
    def batch(
        paths: list[Path],
        *,
        output_dir: Path | None = None,
        quality: int = 85,
        max_width: int | None = None,
        max_height: int | None = None,
        convert_to: str | None = None,
        overwrite: bool = False,
    ) -> list[dict[str, Any]]:
        results: list[dict[str, Any]] = []
        for p in paths:
            if not p.exists():
                results.append({"path": str(p), "error": "File not found"})
                continue
            out: Path | None
            if convert_to:
                out = (output_dir or p.parent) / f"{p.stem}.{convert_to}"
                try:
                    r = ImageService.convert(p, out, quality=quality, overwrite=overwrite)
                    r["status"] = "converted"
                    results.append(r)
                except Exception as e:
                    results.append({"path": str(p), "error": str(e)})
            else:
                out = (output_dir or p.parent) / p.name if output_dir else None
                try:
                    r = ImageService.compress(
                        p,
                        out,
                        quality=quality,
                        max_width=max_width,
                        max_height=max_height,
                        overwrite=overwrite,
                    )
                    r["status"] = "compressed"
                    results.append(r)
                except Exception as e:
                    results.append({"path": str(p), "error": str(e)})
        return results
