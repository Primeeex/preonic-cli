"""Image manipulation service."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from preonic.exceptions import CommandError

if TYPE_CHECKING:
    from pathlib import Path

    from PIL import Image as PILImage


__all__ = [
    "ImageService",
]

_SUPPORTED_FORMATS = {"jpg", "jpeg", "png", "webp"}


class ImageService:
    """Compress, convert, and inspect images."""

    @staticmethod
    def _get_image(img: PILImage.Image | None, path: Path) -> PILImage.Image:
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

        with Image.open(path) as img:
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
        preserve_metadata: bool = False,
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

        with Image.open(path) as img:
            original_size = path.stat().st_size

            if max_width or max_height:
                img.thumbnail(
                    (max_width or img.width, max_height or img.height), Image.Resampling.LANCZOS
                )

            save_kwargs: dict[str, Any] = {"quality": quality, "optimize": True}
            ext = out.suffix.lower()
            if ext in (".jpg", ".jpeg"):
                save_kwargs["progressive"] = True
            elif ext == ".webp":
                pass

            if preserve_metadata and ext in (".jpg", ".jpeg"):
                exif_data = ImageService._get_exif_bytes(img)
                if exif_data:
                    save_kwargs["exif"] = exif_data

            convert_img: PILImage.Image | None = None
            if img.mode in ("RGBA", "P") and ext in (".jpg", ".jpeg"):
                convert_img = img.convert("RGB")
                save_img = convert_img
            else:
                save_img = img

            save_img.save(out, **save_kwargs)
            new_size = out.stat().st_size
            saved_width = save_img.width
            saved_height = save_img.height
            if convert_img is not None:
                convert_img.close()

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
            "metadata_preserved": preserve_metadata,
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

        convert_img: PILImage.Image | None = None
        with Image.open(path) as img:
            save_kwargs: dict[str, Any] = {"quality": quality, "optimize": True}
            if ext in ("jpg", "jpeg"):
                save_kwargs["progressive"] = True

            if img.mode in ("RGBA", "P") and ext in ("jpg", "jpeg"):
                convert_img = img.convert("RGB")
                save_img = convert_img
            else:
                save_img = img

            save_img.save(output, **save_kwargs)
            new_size = output.stat().st_size
        if convert_img is not None:
            convert_img.close()

        return {
            "path": str(output),
            "format": ext,
            "size_bytes": new_size,
        }

    @staticmethod
    def metadata(path: Path) -> dict[str, Any]:
        return ImageService.info(path)

    @staticmethod
    def discover_images(directory: Path, recursive: bool = False) -> list[Path]:
        paths: list[Path] = []
        if recursive:
            for entry in directory.rglob("*"):
                if entry.is_file() and entry.suffix.lower().lstrip(".") in _SUPPORTED_FORMATS:
                    paths.append(entry)
        else:
            for entry in directory.iterdir():
                if entry.is_file() and entry.suffix.lower().lstrip(".") in _SUPPORTED_FORMATS:
                    paths.append(entry)
        return sorted(paths)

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
        preserve_metadata: bool = False,
        recursive: bool = False,
    ) -> list[dict[str, Any]]:
        expanded: list[Path] = []
        for p in paths:
            if p.is_dir():
                expanded.extend(ImageService.discover_images(p, recursive=recursive))
            else:
                expanded.append(p)

        results: list[dict[str, Any]] = []
        for p in expanded:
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
                        preserve_metadata=preserve_metadata,
                    )
                    r["status"] = "compressed"
                    results.append(r)
                except Exception as e:
                    results.append({"path": str(p), "error": str(e)})
        return results

    @staticmethod
    def _get_exif_bytes(img: Any) -> bytes | None:
        exif_data = img.info.get("exif")
        if exif_data:
            return exif_data if isinstance(exif_data, bytes) else None
        return None

    @staticmethod
    def resize(
        path: Path,
        output: Path,
        *,
        width: int | None = None,
        height: int | None = None,
        percentage: float | None = None,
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

        if output.exists() and not overwrite:
            raise CommandError(f"Output exists: {output}. Use --overwrite to replace.")

        with Image.open(path) as img:
            original_width = img.width
            original_height = img.height

            if percentage is not None:
                new_width = int(original_width * percentage / 100)
                new_height = int(original_height * percentage / 100)
            elif width is not None and height is not None:
                new_width = width
                new_height = height
            elif width is not None:
                ratio = width / original_width
                new_width = width
                new_height = int(original_height * ratio)
            elif height is not None:
                ratio = height / original_height
                new_height = height
                new_width = int(original_width * ratio)
            elif max_width is not None or max_height is not None:
                mw = max_width or original_width
                mh = max_height or original_height
                ratio = min(mw / original_width, mh / original_height)
                new_width = int(original_width * ratio)
                new_height = int(original_height * ratio)
            else:
                raise CommandError(
                    "Specify dimensions (--width/--height/--percentage/--max-width/--max-height)."
                )

            resample = getattr(Image, "LANCZOS", getattr(Image, "Resampling", None)) or 3
            resized = img.resize((new_width, new_height), resample)

            save_kwargs: dict[str, Any] = {"optimize": True}
            ext = output.suffix.lower()
            if ext in (".jpg", ".jpeg"):
                save_kwargs["quality"] = 90

            convert_resized: PILImage.Image | None = None
            if resized.mode in ("RGBA", "P") and ext in (".jpg", ".jpeg"):
                convert_resized = resized.convert("RGB")
                save_img = convert_resized
            else:
                save_img = resized

            save_img.save(output, **save_kwargs)
            new_size = output.stat().st_size
            resized.close()
        if convert_resized is not None:
            convert_resized.close()

        return {
            "path": str(output),
            "original_size": path.stat().st_size,
            "new_size": new_size,
            "original_width": original_width,
            "original_height": original_height,
            "new_width": new_width,
            "new_height": new_height,
        }
