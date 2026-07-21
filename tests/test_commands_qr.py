from __future__ import annotations

from typing import TYPE_CHECKING
from unittest.mock import MagicMock, patch

if TYPE_CHECKING:
    from collections.abc import Generator

import pytest
from PIL import Image

from preonic.cli import create_app

if TYPE_CHECKING:
    from pathlib import Path

    from typer.testing import CliRunner


def _create_test_image(path: Path) -> None:
    img = Image.new("RGB", (100, 100), color="white")
    img.save(path, "PNG")


@pytest.fixture(autouse=True)
def _mock_qr_deps() -> Generator[None, None, None]:
    """Mock qrcode and pyzbar since they are optional deps unavailable on CI."""
    mock_qrcode = MagicMock()
    mock_qrcode.QRCode.return_value = mock_qrcode
    mock_qrcode.make_image.return_value = MagicMock()
    mock_qrcode.constants.ERROR_CORRECT_L = 1
    mock_qrcode.version = 1
    mock_qrcode.modules_count = 21

    mock_pyzbar = MagicMock()
    mock_pyzbar_pyzbar = MagicMock()
    mock_pyzbar_pyzbar.decode.return_value = []
    mock_pyzbar.pyzbar = mock_pyzbar_pyzbar

    with patch.dict(
        "sys.modules",
        {
            "qrcode": mock_qrcode,
            "qrcode.constants": MagicMock(ERROR_CORRECT_L=1),
            "pyzbar": mock_pyzbar,
            "pyzbar.pyzbar": mock_pyzbar_pyzbar,
            "pyzbar.wrapper": MagicMock(),
            "pyzbar.zbar_library": MagicMock(),
        },
    ):
        yield


class TestQRCommand:
    def test_help(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["qr", "--help"])
        assert result.exit_code == 0

    def test_callback_no_subcommand(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["qr"])
        assert result.exit_code == 0
        assert "preonic qr --help" in result.output

    def test_generate(self, runner: CliRunner, tmp_path: Path) -> None:
        out = tmp_path / "qr.png"
        app = create_app()
        result = runner.invoke(app, ["qr", "generate", "hello", "--output", str(out)])
        assert result.exit_code == 0
        assert "QR code saved" in result.output or "hello" in result.output

    def test_generate_help(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["qr", "generate", "--help"])
        assert result.exit_code == 0

    def test_decode(self, runner: CliRunner, tmp_path: Path) -> None:
        p = tmp_path / "test.png"
        _create_test_image(p)

        mock_obj = MagicMock()
        mock_obj.data.decode.return_value = "decoded content"
        mock_obj.type = "QRCODE"
        mock_obj.rect.left = 0
        mock_obj.rect.top = 0
        mock_obj.rect.width = 100
        mock_obj.rect.height = 100

        with patch("pyzbar.pyzbar.decode", return_value=[mock_obj]) as mock_decode:
            app = create_app()
            result = runner.invoke(app, ["qr", "decode", str(p)])
            assert result.exit_code == 0
            assert "decoded content" in result.output
            mock_decode.assert_called_once()

    def test_decode_json(self, runner: CliRunner, tmp_path: Path) -> None:
        p = tmp_path / "test.png"
        _create_test_image(p)

        mock_obj = MagicMock()
        mock_obj.data.decode.return_value = "json test"
        mock_obj.type = "QRCODE"
        mock_obj.rect.left = 0
        mock_obj.rect.top = 0
        mock_obj.rect.width = 50
        mock_obj.rect.height = 50

        with patch("pyzbar.pyzbar.decode", return_value=[mock_obj]):
            app = create_app()
            result = runner.invoke(app, ["--json", "qr", "decode", str(p)])
            assert result.exit_code == 0
            assert '"decoded"' in result.output
            assert '"json test"' in result.output

    def test_decode_no_qr(self, runner: CliRunner, tmp_path: Path) -> None:
        p = tmp_path / "test.png"
        _create_test_image(p)

        with patch("pyzbar.pyzbar.decode", return_value=[]):
            app = create_app()
            result = runner.invoke(app, ["qr", "decode", str(p)])
            assert result.exit_code != 0
            assert "No QR code" in result.output

    def test_decode_not_found(self, runner: CliRunner, tmp_path: Path) -> None:
        app = create_app()
        result = runner.invoke(app, ["qr", "decode", str(tmp_path / "nope.png")])
        assert result.exit_code != 0
        assert "not found" in result.output.lower()

    def test_decode_help(self, runner: CliRunner) -> None:
        app = create_app()
        result = runner.invoke(app, ["qr", "decode", "--help"])
        assert result.exit_code == 0
