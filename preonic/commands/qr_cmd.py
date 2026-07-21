"""QR code commands — generate and decode QR codes."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Annotated

import typer

from preonic.core.context import get_context
from preonic.formatters.output import console, print_error, print_success

app = typer.Typer(
    name="qr",
    help="Generate and decode QR codes.",
    invoke_without_command=True,
)


@app.callback(invoke_without_command=True)
def _main(ctx: typer.Context) -> None:
    if ctx.invoked_subcommand is not None:
        return
    console.print("Use [cyan]'preonic qr --help'[/] for available commands.")


@app.command()
def generate(
    ctx: typer.Context,
    text: Annotated[str, typer.Argument(help="Text or URL to encode.")],
    output: Annotated[str | None, typer.Option("--output", "-o", help="Output file path.")] = None,
    size: Annotated[int, typer.Option("--size", "-s", help="Box size in pixels.")] = 10,
    border: Annotated[int, typer.Option("--border", "-b", help="Border size in boxes.")] = 4,
) -> None:
    """Generate a QR code from text."""
    obj = get_context(ctx)

    try:
        import qrcode
    except ImportError:
        print_error("qrcode package not installed. Install with: pip install qrcode[pil]")
        raise typer.Exit(code=1) from None

    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=size,
        border=border,
    )
    qr.add_data(text)
    qr.make(fit=True)

    img = qr.make_image(fill_color="black", back_color="white")

    if output:
        out_path = Path(output)
        img.save(str(out_path))
    else:
        out_path = Path("qr_code.png")
        img.save(str(out_path))

    data = {
        "text": text,
        "output": str(out_path.resolve()),
        "version": qr.version,
        "box_size": size,
        "border": border,
    }

    if obj.json_mode:
        console.print(json.dumps(data, indent=2))
        return

    from rich.table import Table

    table = Table(show_header=False, box=None, padding=(0, 2))
    table.add_column("Property", style="bold cyan")
    table.add_column("Value")

    table.add_row("Text", text)
    table.add_row("Output", str(out_path))
    table.add_row("QR Version", str(qr.version))

    console.print(table)
    print_success(f"QR code saved to {out_path}")


@app.command()
def decode(
    ctx: typer.Context,
    filepath: Annotated[str, typer.Argument(help="Path to the QR code image.")],
) -> None:
    """Decode a QR code from an image file."""
    obj = get_context(ctx)
    path = Path(filepath)

    if not path.is_file():
        print_error(f"File not found: {filepath}")
        raise typer.Exit(code=1)

    try:
        from PIL import Image
    except ImportError:
        print_error("Pillow is required. Install with: pip install Pillow")
        raise typer.Exit(code=1) from None

    try:
        from pyzbar.pyzbar import decode as pyzbar_decode
    except ImportError as e:
        if "zbar" in str(e).lower():
            print_error(
                "zbar shared library not found. Install with:\n"
                "  Ubuntu/Debian: sudo apt install libzbar0\n"
                "  Fedora: sudo dnf install zbar\n"
                "  macOS: brew install zbar\n"
                "  Windows: pyzbar includes the DLL, or choco install zbar"
            )
        else:
            print_error("pyzbar is required. Install with: pip install pyzbar")
        raise typer.Exit(code=1) from None

    img = Image.open(str(path))
    results = pyzbar_decode(img)

    if not results:
        print_error("No QR code found in the image.")
        raise typer.Exit(code=1)

    decoded_texts = [r.data.decode("utf-8") for r in results]

    data = {
        "file": str(path.resolve()),
        "decoded": decoded_texts,
        "count": len(decoded_texts),
    }

    if obj.json_mode:
        console.print(json.dumps(data, indent=2))
        return

    from rich.table import Table

    table = Table(show_header=False, box=None, padding=(0, 2))
    table.add_column("Property", style="bold cyan")
    table.add_column("Value")

    table.add_row("File", str(path.name))
    table.add_row("QR Codes Found", str(len(decoded_texts)))

    for i, text in enumerate(decoded_texts, 1):
        table.add_row(f"Content {i}", text)

    console.print(table)
    print_success(f"Decoded {len(decoded_texts)} QR code(s)")
