"""Advanced image conversion service — batch directory processing and format-aware profiles."""

from __future__ import annotations

from pathlib import Path  # noqa: TC003
from typing import TYPE_CHECKING, Any

from preonic.exceptions import CommandError
from preonic.services.image_service import ImageService

if TYPE_CHECKING:
    from collections.abc import Sequence

__all__ = [
    "ImageConversionService",
]


class ImageConversionService:
    """Higher-level image conversion with directory processing, profiles, and progress."""

    @staticmethod
    def convert_directory(
        directory: Path,
        output_dir: Path,
        target_format: str,
        *,
        recursive: bool = False,
        quality: int = 90,
        overwrite: bool = False,
    ) -> list[dict[str, Any]]:
        if not directory.is_dir():
            raise CommandError(f"Not a directory: {directory}")

        output_dir.mkdir(parents=True, exist_ok=True)
        images = ImageService.discover_images(directory, recursive=recursive)
        if not images:
            return []

        paths: list[Path] = []
        for img in images:
            out_name = f"{img.stem}.{target_format}"
            out_path = output_dir / out_name
            if out_path.exists() and not overwrite:
                continue
            paths.append(img)

        if not paths:
            return []

        return ImageService.batch(
            paths,
            output_dir=output_dir,
            convert_to=target_format,
            quality=quality,
            overwrite=overwrite,
        )

    @staticmethod
    def convert_with_profile(
        paths: Sequence[Path],
        profile: str = "web",
        *,
        output_dir: Path | None = None,
        overwrite: bool = False,
    ) -> list[dict[str, Any]]:
        profiles: dict[str, dict[str, Any]] = {
            "web": {"convert_to": "webp", "quality": 80, "max_width": 1920},
            "thumbnail": {"convert_to": "jpg", "quality": 60, "max_width": 300, "max_height": 300},
            "high": {"quality": 95, "convert_to": None},
            "archive": {"quality": 85, "convert_to": "png"},
        }
        config = profiles.get(profile)
        if config is None:
            raise CommandError(
                f"Unknown profile: {profile}. Available: {', '.join(sorted(profiles))}"
            )

        return ImageService.batch(
            list(paths),
            output_dir=output_dir,
            quality=config.get("quality", 85),
            max_width=config.get("max_width"),
            max_height=config.get("max_height"),
            convert_to=config.get("convert_to"),
            overwrite=overwrite,
        )

    @staticmethod
    def available_profiles() -> list[str]:
        return ["web", "thumbnail", "high", "archive"]
