"""Image manipulation commands."""

from __future__ import annotations

import json as json_mod
from pathlib import Path
from typing import Annotated

import typer

from preonic.core.context import get_context
from preonic.exceptions import CommandError
from preonic.formatters.output import console, print_error, print_info, print_success

app = typer.Typer(
    invoke_without_command=True,
    help="Compress, convert, and inspect images.",
)


@app.callback(invoke_without_command=True)
def _main(ctx: typer.Context) -> None:
    if ctx.invoked_subcommand is not None:
        return
    console.print("Use [cyan]'preonic image --help'[/] for available commands.")


@app.command()
def compress(
    ctx: typer.Context,
    file: Annotated[str, typer.Argument(help="Image file path.")],
    output: Annotated[str | None, typer.Option("--output", "-o", help="Output file path.")] = None,
    quality: Annotated[
        int, typer.Option("--quality", "-q", help="JPEG/WebP quality (1-100).")
    ] = 85,
    max_width: Annotated[
        int | None, typer.Option("--max-width", "-w", help="Maximum width in pixels.")
    ] = None,
    max_height: Annotated[
        int | None, typer.Option("--max-height", "-h", help="Maximum height in pixels.")
    ] = None,
    overwrite: Annotated[
        bool, typer.Option("--overwrite", help="Overwrite existing output.")
    ] = False,
    dry_run: Annotated[
        bool, typer.Option("--dry-run", help="Show what would be done without actually doing it.")
    ] = False,
    force: Annotated[
        bool,
        typer.Option("--force", "-f", help="Force overwrite without confirmation."),
    ] = False,
) -> None:
    """Compress an image file."""
    from preonic.services.image_service import ImageService

    obj = get_context(ctx)
    path = Path(file)

    if dry_run:
        if obj.json_mode:
            console.print(
                json_mod.dumps({"dry_run": True, "file": str(path), "quality": quality}, indent=2)
            )
        else:
            print_info(f"[DRY RUN] Would compress {path} (quality={quality})")
        return

    try:
        result = ImageService.compress(
            path,
            output=Path(output) if output else None,
            quality=quality,
            max_width=max_width,
            max_height=max_height,
            overwrite=overwrite or force,
        )
    except (CommandError, FileNotFoundError) as exc:
        print_error(str(exc))
        raise typer.Exit(code=1) from exc

    if obj.json_mode:
        console.print(json_mod.dumps(result, indent=2))
    else:
        savings = result["savings_percent"]
        if savings >= 0:
            print_success(f"Compressed: {result['savings_bytes'] / 1024:.1f} KB saved ({savings}%)")
        else:
            print_info(f"Output ({result['compressed_size'] / 1024:.1f} KB)")
        console.print(f"  Original: {result['original_size'] / 1024:.1f} KB")
        console.print(f"  Compressed: {result['compressed_size'] / 1024:.1f} KB")


@app.command()
def convert(
    ctx: typer.Context,
    file: Annotated[str, typer.Argument(help="Source image file.")],
    output: Annotated[str, typer.Argument(help="Output file path.")],
    quality: Annotated[int, typer.Option("--quality", "-q", help="Output quality (1-100).")] = 90,
    overwrite: Annotated[
        bool, typer.Option("--overwrite", help="Overwrite existing output.")
    ] = False,
    dry_run: Annotated[
        bool, typer.Option("--dry-run", help="Show what would be done without actually doing it.")
    ] = False,
    force: Annotated[
        bool,
        typer.Option("--force", "-f", help="Force overwrite without confirmation."),
    ] = False,
) -> None:
    """Convert an image to a different format."""
    from preonic.services.image_service import ImageService

    obj = get_context(ctx)

    if dry_run:
        if obj.json_mode:
            console.print(
                json_mod.dumps({"dry_run": True, "file": file, "output": output}, indent=2)
            )
        else:
            print_info(f"[DRY RUN] Would convert {file} to {output}")
        return

    try:
        result = ImageService.convert(
            Path(file), Path(output), quality=quality, overwrite=overwrite or force
        )
    except (CommandError, FileNotFoundError) as exc:
        print_error(str(exc))
        raise typer.Exit(code=1) from exc

    if obj.json_mode:
        console.print(json_mod.dumps(result, indent=2))
    else:
        print_success(
            f"Converted to {result['format']}: {result['path']} ({result['size_bytes'] / 1024:.1f} KB)"
        )


@app.command()
def info(
    ctx: typer.Context,
    file: Annotated[str, typer.Argument(help="Image file path.")],
) -> None:
    """Show image information."""
    from preonic.services.image_service import ImageService

    obj = get_context(ctx)

    try:
        info = ImageService.info(Path(file))
    except (CommandError, FileNotFoundError) as exc:
        print_error(str(exc))
        raise typer.Exit(code=1) from exc

    if obj.json_mode:
        console.print(json_mod.dumps(info, indent=2, default=str))
    else:
        from rich.table import Table

        table = Table(show_header=False, box=None, padding=(0, 2))
        table.add_column("Property", style="bold cyan")
        table.add_column("Value")

        table.add_row("Path", info["path"])
        table.add_row("Format", info["format"])
        table.add_row("Mode", info["mode"])
        table.add_row("Dimensions", f"{info['width']} x {info['height']}")
        table.add_row("Size", f"{info['size_bytes'] / 1024:.1f} KB")
        table.add_row("Aspect Ratio", str(info["aspect_ratio"]))

        if "exif" in info:
            table.add_row("", "")
            for k, v in info["exif"].items():
                table.add_row(f"[dim]{k}[/]", str(v)[:80])

        console.print(table)


@app.command()
def metadata(
    ctx: typer.Context,
    file: Annotated[str, typer.Argument(help="Image file path.")],
) -> None:
    """Extract image metadata and EXIF data."""
    from preonic.services.image_service import ImageService

    obj = get_context(ctx)

    try:
        data = ImageService.metadata(Path(file))
    except (CommandError, FileNotFoundError) as exc:
        print_error(str(exc))
        raise typer.Exit(code=1) from exc

    if obj.json_mode:
        console.print(json_mod.dumps(data, indent=2, default=str))
    else:
        from rich.table import Table

        table = Table(show_header=False, box=None, padding=(0, 2))
        table.add_column("Field", style="bold cyan")
        table.add_column("Value")

        for k, v in data.items():
            if k == "exif":
                table.add_row("", "")
                table.add_row("[bold]EXIF[/]", "")
                for ek, ev in v.items():
                    table.add_row(f"  {ek}", str(ev)[:100])
            else:
                table.add_row(k.replace("_", " ").title(), str(v))

        console.print(table)


@app.command()
def batch(
    ctx: typer.Context,
    files: Annotated[list[str], typer.Argument(help="Image file paths.")],
    output_dir: Annotated[
        str | None, typer.Option("--output-dir", "-o", help="Output directory.")
    ] = None,
    quality: Annotated[int, typer.Option("--quality", "-q", help="Output quality (1-100).")] = 85,
    max_width: Annotated[
        int | None, typer.Option("--max-width", "-w", help="Maximum width in pixels.")
    ] = None,
    max_height: Annotated[
        int | None, typer.Option("--max-height", "-h", help="Maximum height in pixels.")
    ] = None,
    convert_to: Annotated[
        str | None, typer.Option("--convert", "-c", help="Convert to format: jpg, png, webp.")
    ] = None,
    overwrite: Annotated[
        bool, typer.Option("--overwrite", help="Overwrite existing output.")
    ] = False,
    preserve_metadata: Annotated[
        bool, typer.Option("--preserve-metadata", help="Preserve EXIF metadata.")
    ] = False,
    recursive: Annotated[
        bool, typer.Option("--recursive", "-r", help="Process directories recursively.")
    ] = False,
    dry_run: Annotated[
        bool, typer.Option("--dry-run", help="Show what would be done without actually doing it.")
    ] = False,
    force: Annotated[
        bool,
        typer.Option("--force", "-f", help="Force overwrite without confirmation."),
    ] = False,
) -> None:
    """Batch process multiple images."""
    from preonic.services.image_service import ImageService

    obj = get_context(ctx)
    paths = [Path(f) for f in files]

    if dry_run:
        if obj.json_mode:
            console.print(
                json_mod.dumps(
                    {
                        "dry_run": True,
                        "files": files,
                        "output_dir": str(output_dir) if output_dir else None,
                    },
                    indent=2,
                )
            )
        else:
            print_info(f"[DRY RUN] Would process {len(paths)} file(s)")
        return

    results = ImageService.batch(
        paths,
        output_dir=Path(output_dir) if output_dir else None,
        quality=quality,
        max_width=max_width,
        max_height=max_height,
        convert_to=convert_to,
        overwrite=overwrite or force,
        preserve_metadata=preserve_metadata,
        recursive=recursive,
    )

    if obj.json_mode:
        console.print(json_mod.dumps(results, indent=2, default=str))
    else:
        success_count = sum(1 for r in results if "error" not in r)
        error_count = sum(1 for r in results if "error" in r)
        print_info(f"Processed: {success_count} succeeded, {error_count} failed")

        for r in results:
            if "error" in r:
                console.print(f"  [red]! {r['path']}: {r['error']}[/]")
            else:
                savings = r.get("savings_percent", 0)
                label = r.get("status", "ok")
                if savings:
                    console.print(f"  [green]{r['path']}: {savings}% saved[/]")
                else:
                    console.print(f"  [green]{r['path']}: {label}[/]")


@app.command()
def resize(
    ctx: typer.Context,
    file: Annotated[str, typer.Argument(help="Image file path.")],
    output: Annotated[str, typer.Argument(help="Output file path.")],
    width: Annotated[
        int | None, typer.Option("--width", "-w", help="Target width in pixels.")
    ] = None,
    height: Annotated[
        int | None, typer.Option("--height", "-h", help="Target height in pixels.")
    ] = None,
    percentage: Annotated[
        float | None,
        typer.Option("--percentage", "-p", help="Resize by percentage (e.g. 50 for 50%)."),
    ] = None,
    max_width: Annotated[
        int | None, typer.Option("--max-width", help="Maximum width (preserves aspect ratio).")
    ] = None,
    max_height: Annotated[
        int | None, typer.Option("--max-height", help="Maximum height (preserves aspect ratio).")
    ] = None,
    overwrite: Annotated[
        bool, typer.Option("--overwrite", help="Overwrite existing output.")
    ] = False,
) -> None:
    """Resize an image to new dimensions."""
    from preonic.services.image_service import ImageService

    obj = get_context(ctx)

    try:
        result = ImageService.resize(
            Path(file),
            Path(output),
            width=width,
            height=height,
            percentage=percentage,
            max_width=max_width,
            max_height=max_height,
            overwrite=overwrite,
        )
    except (CommandError, FileNotFoundError) as exc:
        print_error(str(exc))
        raise typer.Exit(code=1) from exc

    if obj.json_mode:
        console.print(json_mod.dumps(result, indent=2))
    else:
        print_success(
            f"Resized: {result['original_width']}x{result['original_height']} "
            f"→ {result['new_width']}x{result['new_height']} "
            f"({result['new_size'] / 1024:.1f} KB)"
        )


@app.command()
def crop(
    ctx: typer.Context,
    file: Annotated[str, typer.Argument(help="Input image file path.")],
    output: Annotated[str, typer.Argument(help="Output file path.")],
    left: Annotated[int, typer.Option("--left", "-l", help="Left coordinate.")],
    top: Annotated[int, typer.Option("--top", "-t", help="Top coordinate.")],
    right: Annotated[int, typer.Option("--right", "-r", help="Right coordinate.")],
    bottom: Annotated[int, typer.Option("--bottom", "-b", help="Bottom coordinate.")],
    json_mode: Annotated[bool, typer.Option("--json", help="Output as JSON.")] = False,
) -> None:
    """Crop an image to given coordinates."""
    try:
        from PIL import Image
    except ImportError:
        print_error("Pillow is required. Install it with: pip install Pillow")
        raise typer.Exit(code=1) from None

    obj = get_context(ctx)
    use_json = json_mode or obj.json_mode
    in_path = Path(file)
    out_path = Path(output)

    try:
        with Image.open(in_path) as img:
            cropped = img.crop((left, top, right, bottom))
            cropped.save(out_path)
    except Exception as exc:
        print_error(str(exc))
        raise typer.Exit(code=1) from exc

    new_size = int(out_path.stat().st_size)
    result = {
        "input": str(in_path),
        "output": str(out_path),
        "crop_box": [left, top, right, bottom],
        "new_size": new_size,
    }

    if use_json:
        console.print(json_mod.dumps(result, indent=2))
    else:
        print_success(
            f"Cropped to {right - left}x{bottom - top} ({new_size / 1024:.1f} KB) → {out_path}"
        )


@app.command()
def rotate(
    ctx: typer.Context,
    file: Annotated[str, typer.Argument(help="Input image file path.")],
    output: Annotated[str, typer.Argument(help="Output file path.")],
    degrees: Annotated[float, typer.Option("--degrees", "-d", help="Rotation angle in degrees.")],
    expand: Annotated[
        bool, typer.Option("--expand", help="Expand output to fit rotated image.")
    ] = False,
    json_mode: Annotated[bool, typer.Option("--json", help="Output as JSON.")] = False,
) -> None:
    """Rotate an image by given degrees."""
    try:
        from PIL import Image
    except ImportError:
        print_error("Pillow is required. Install it with: pip install Pillow")
        raise typer.Exit(code=1) from None

    obj = get_context(ctx)
    use_json = json_mode or obj.json_mode
    in_path = Path(file)
    out_path = Path(output)

    try:
        with Image.open(in_path) as img:
            rotated = img.rotate(degrees, expand=expand)
            rotated.save(out_path)
    except Exception as exc:
        print_error(str(exc))
        raise typer.Exit(code=1) from exc

    new_size = int(out_path.stat().st_size)
    result = {
        "input": str(in_path),
        "output": str(out_path),
        "degrees": degrees,
        "expand": expand,
        "new_size": new_size,
    }

    if use_json:
        console.print(json_mod.dumps(result, indent=2))
    else:
        print_success(
            f"Rotated {degrees}° ({'expanded' if expand else 'no expand'}) "
            f"({new_size / 1024:.1f} KB) → {out_path}"
        )


@app.command()
def flip(
    ctx: typer.Context,
    file: Annotated[str, typer.Argument(help="Input image file path.")],
    output: Annotated[str, typer.Argument(help="Output file path.")],
    horizontal: Annotated[
        bool, typer.Option("--horizontal", help="Flip horizontally (left-right).")
    ] = False,
    vertical: Annotated[
        bool, typer.Option("--vertical", help="Flip vertically (top-bottom).")
    ] = False,
    json_mode: Annotated[bool, typer.Option("--json", help="Output as JSON.")] = False,
) -> None:
    """Flip an image horizontally or vertically."""
    try:
        from PIL import Image
    except ImportError:
        print_error("Pillow is required. Install it with: pip install Pillow")
        raise typer.Exit(code=1) from None

    obj = get_context(ctx)
    use_json = json_mode or obj.json_mode
    in_path = Path(file)
    out_path = Path(output)

    if not horizontal and not vertical:
        print_error("Specify at least one of --horizontal or --vertical.")
        raise typer.Exit(code=1) from None

    try:
        with Image.open(in_path) as img:
            if horizontal:
                img = img.transpose(Image.Transpose.FLIP_LEFT_RIGHT)  # type: ignore[assignment]
            if vertical:
                img = img.transpose(Image.Transpose.FLIP_TOP_BOTTOM)  # type: ignore[assignment]
            img.save(out_path)
    except Exception as exc:
        print_error(str(exc))
        raise typer.Exit(code=1) from exc

    direction = []
    if horizontal:
        direction.append("horizontal")
    if vertical:
        direction.append("vertical")

    new_size = int(out_path.stat().st_size)
    result = {
        "input": str(in_path),
        "output": str(out_path),
        "direction": "+".join(direction),
        "new_size": new_size,
    }

    if use_json:
        console.print(json_mod.dumps(result, indent=2))
    else:
        print_success(f"Flipped {'/'.join(direction)} ({new_size / 1024:.1f} KB) → {out_path}")


@app.command()
def grayscale(
    ctx: typer.Context,
    file: Annotated[str, typer.Argument(help="Input image file path.")],
    output: Annotated[str, typer.Argument(help="Output file path.")],
    json_mode: Annotated[bool, typer.Option("--json", help="Output as JSON.")] = False,
) -> None:
    """Convert an image to grayscale."""
    try:
        from PIL import Image
    except ImportError:
        print_error("Pillow is required. Install it with: pip install Pillow")
        raise typer.Exit(code=1) from None

    obj = get_context(ctx)
    use_json = json_mode or obj.json_mode
    in_path = Path(file)
    out_path = Path(output)

    try:
        with Image.open(in_path) as img:
            gray = img.convert("L")
            gray.save(out_path)
    except Exception as exc:
        print_error(str(exc))
        raise typer.Exit(code=1) from exc

    new_size = int(out_path.stat().st_size)
    result = {
        "input": str(in_path),
        "output": str(out_path),
        "new_size": new_size,
    }

    if use_json:
        console.print(json_mod.dumps(result, indent=2))
    else:
        print_success(f"Converted to grayscale ({new_size / 1024:.1f} KB) → {out_path}")
