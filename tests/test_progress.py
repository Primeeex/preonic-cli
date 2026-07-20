"""Tests for progress infrastructure."""

from __future__ import annotations

from preonic.formatters.progress import byte_progress, download_progress, spinner, task_progress


class TestProgress:
    def test_task_progress_context(self) -> None:
        with task_progress("test", total=10) as progress:
            assert progress is not None

    def test_spinner_context(self) -> None:
        with spinner("loading") as progress:
            assert progress is not None

    def test_byte_progress_context(self) -> None:
        with byte_progress("downloading", total=100) as progress:
            assert progress is not None

    def test_download_progress_context(self) -> None:
        with download_progress("dl", total=50) as progress:
            assert progress is not None
