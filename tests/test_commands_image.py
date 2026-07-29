from __future__ import annotations

from typing import TYPE_CHECKING

from PIL import Image

from preonic.cli import create_app

if TYPE_CHECKING:
    from pathlib import Path

    from typer.testing import CliRunner


def _create_test_image(path: Path, size: tuple[int, int] = (100, 100)) -> None:
    img = Image.new("RGB", size, color="red")
    img.save(path, "PNG")


class TestImageCommand:
    def test_help(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["image", "--help"])
        assert result.exit_code == 0

    def test_callback_no_subcommand(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["image"])
        assert result.exit_code == 0
        assert "preonic image --help" in result.output

    def test_info(self, runner: CliRunner, tmp_path: Path) -> None:
        p = tmp_path / "test.png"
        _create_test_image(p)
        app = create_app()
        result = runner.invoke(app, ["image", "info", str(p)])
        assert result.exit_code == 0
        assert "PNG" in result.output
        assert "100 x 100" in result.output

    def test_info_json(self, runner: CliRunner, tmp_path: Path) -> None:
        p = tmp_path / "test.png"
        _create_test_image(p)
        app = create_app()
        result = runner.invoke(app, ["--json", "image", "info", str(p)])
        assert result.exit_code == 0
        assert '"format": "PNG"' in result.output

    def test_info_not_found(self, runner: CliRunner, tmp_path: Path) -> None:
        app = create_app()
        result = runner.invoke(app, ["image", "info", str(tmp_path / "nope.png")])
        assert result.exit_code != 0

    def test_compress(self, runner: CliRunner, tmp_path: Path) -> None:
        p = tmp_path / "input.png"
        _create_test_image(p)
        app = create_app()
        result = runner.invoke(app, ["image", "compress", str(p)])
        assert result.exit_code == 0
        assert "Compressed" in result.output or "saved" in result.output

    def test_compress_json(self, runner: CliRunner, tmp_path: Path) -> None:
        p = tmp_path / "input.png"
        _create_test_image(p)
        app = create_app()
        result = runner.invoke(app, ["--json", "image", "compress", str(p)])
        assert result.exit_code == 0
        assert "compressed_size" in result.output

    def test_compress_with_options(self, runner: CliRunner, tmp_path: Path) -> None:
        p = tmp_path / "input.png"
        out = tmp_path / "out.png"
        _create_test_image(p, (200, 200))
        app = create_app()
        result = runner.invoke(
            app, ["image", "compress", str(p), "--output", str(out), "--quality", "50"]
        )
        assert result.exit_code == 0
        assert out.exists()

    def test_compress_file_not_found(self, runner: CliRunner, tmp_path: Path) -> None:
        app = create_app()
        result = runner.invoke(app, ["image", "compress", str(tmp_path / "nope.png")])
        assert result.exit_code != 0

    def test_convert(self, runner: CliRunner, tmp_path: Path) -> None:
        p = tmp_path / "input.png"
        out = tmp_path / "output.jpg"
        _create_test_image(p)
        app = create_app()
        result = runner.invoke(app, ["image", "convert", str(p), str(out)])
        assert result.exit_code == 0
        assert "Converted" in result.output
        assert out.exists()

    def test_convert_json(self, runner: CliRunner, tmp_path: Path) -> None:
        p = tmp_path / "input.png"
        out = tmp_path / "output.jpg"
        _create_test_image(p)
        app = create_app()
        result = runner.invoke(app, ["--json", "image", "convert", str(p), str(out)])
        assert result.exit_code == 0
        assert '"format": "jpg"' in result.output

    def test_convert_file_not_found(self, runner: CliRunner, tmp_path: Path) -> None:
        app = create_app()
        result = runner.invoke(
            app, ["image", "convert", str(tmp_path / "nope.png"), str(tmp_path / "out.jpg")]
        )
        assert result.exit_code != 0

    def test_metadata(self, runner: CliRunner, tmp_path: Path) -> None:
        p = tmp_path / "test.png"
        _create_test_image(p)
        app = create_app()
        result = runner.invoke(app, ["image", "metadata", str(p)])
        assert result.exit_code == 0
        assert "PNG" in result.output

    def test_metadata_json(self, runner: CliRunner, tmp_path: Path) -> None:
        p = tmp_path / "test.png"
        _create_test_image(p)
        app = create_app()
        result = runner.invoke(app, ["--json", "image", "metadata", str(p)])
        assert result.exit_code == 0
        assert '"format": "PNG"' in result.output

    def test_metadata_not_found(self, runner: CliRunner, tmp_path: Path) -> None:
        app = create_app()
        result = runner.invoke(app, ["image", "metadata", str(tmp_path / "nope.png")])
        assert result.exit_code != 0

    def test_batch(self, runner: CliRunner, tmp_path: Path) -> None:
        input_dir = tmp_path / "input"
        output_dir = tmp_path / "output"
        input_dir.mkdir()
        _create_test_image(input_dir / "a.png", (50, 50))
        _create_test_image(input_dir / "b.png", (60, 60))
        app = create_app()
        result = runner.invoke(app, ["image", "batch", str(input_dir), str(output_dir)])
        assert result.exit_code == 0
        assert "succeeded" in result.output

    def test_batch_json(self, runner: CliRunner, tmp_path: Path) -> None:
        input_dir = tmp_path / "input"
        output_dir = tmp_path / "output"
        input_dir.mkdir()
        _create_test_image(input_dir / "a.png", (50, 50))
        app = create_app()
        result = runner.invoke(app, ["--json", "image", "batch", str(input_dir), str(output_dir)])
        assert result.exit_code == 0
        assert '"status"' in result.output

    def test_batch_with_convert(self, runner: CliRunner, tmp_path: Path) -> None:
        input_dir = tmp_path / "input"
        output_dir = tmp_path / "output"
        input_dir.mkdir()
        _create_test_image(input_dir / "a.png", (50, 50))
        app = create_app()
        result = runner.invoke(
            app, ["image", "batch", str(input_dir), str(output_dir), "--convert", "jpg"]
        )
        assert result.exit_code == 0

    def test_batch_with_max_width(self, runner: CliRunner, tmp_path: Path) -> None:
        input_dir = tmp_path / "input"
        output_dir = tmp_path / "output"
        input_dir.mkdir()
        _create_test_image(input_dir / "wide.png", (300, 100))
        app = create_app()
        result = runner.invoke(
            app, ["image", "batch", str(input_dir), str(output_dir), "--max-width", "100"]
        )
        assert result.exit_code == 0

    def test_batch_recursive(self, runner: CliRunner, tmp_path: Path) -> None:
        input_dir = tmp_path / "input"
        sub = input_dir / "sub"
        sub.mkdir(parents=True)
        output_dir = tmp_path / "output"
        _create_test_image(input_dir / "a.png", (50, 50))
        _create_test_image(sub / "b.png", (60, 60))
        app = create_app()
        result = runner.invoke(
            app, ["image", "batch", str(input_dir), str(output_dir), "--recursive"]
        )
        assert result.exit_code == 0

    def test_resize(self, runner: CliRunner, tmp_path: Path) -> None:
        p = tmp_path / "input.png"
        out = tmp_path / "resized.png"
        _create_test_image(p, (200, 100))
        app = create_app()
        result = runner.invoke(app, ["image", "resize", str(p), str(out), "--width", "100"])
        assert result.exit_code == 0
        assert "Resized" in result.output
        assert out.exists()

    def test_resize_json(self, runner: CliRunner, tmp_path: Path) -> None:
        p = tmp_path / "input.png"
        out = tmp_path / "resized.png"
        _create_test_image(p, (200, 100))
        app = create_app()
        result = runner.invoke(
            app, ["--json", "image", "resize", str(p), str(out), "--width", "100"]
        )
        assert result.exit_code == 0
        assert '"new_width"' in result.output

    def test_resize_by_percentage(self, runner: CliRunner, tmp_path: Path) -> None:
        p = tmp_path / "input.png"
        out = tmp_path / "resized.png"
        _create_test_image(p, (200, 200))
        app = create_app()
        result = runner.invoke(app, ["image", "resize", str(p), str(out), "--percentage", "50"])
        assert result.exit_code == 0

    def test_resize_file_not_found(self, runner: CliRunner, tmp_path: Path) -> None:
        app = create_app()
        result = runner.invoke(
            app,
            [
                "image",
                "resize",
                str(tmp_path / "nope.png"),
                str(tmp_path / "out.png"),
                "--width",
                "100",
            ],
        )
        assert result.exit_code != 0
