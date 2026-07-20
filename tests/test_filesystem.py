"""Tests for file system services."""

from __future__ import annotations

from pathlib import Path

import pytest

from preonic.exceptions import FilesystemError
from preonic.services.filesystem import (
    atomic_write,
    copy_file,
    create_temp_dir,
    file_info,
    filter_files,
    hash_file,
    is_readable,
    is_writable,
    move_file,
    safe_delete,
    walk_directory,
)


class TestWalkDirectory:
    def test_walk_returns_files(self, sample_files: dict[str, Path]) -> None:
        root = sample_files["hello.txt"].parent
        result = walk_directory(root)
        assert len(result) >= 4

    def test_walk_with_include(self, sample_files: dict[str, Path]) -> None:
        root = sample_files["hello.txt"].parent
        result = walk_directory(root, include=["*.txt"])
        assert all(p.suffix == ".txt" for p in result)

    def test_walk_with_exclude(self, sample_files: dict[str, Path]) -> None:
        root = sample_files["hello.txt"].parent
        result = walk_directory(root, exclude=["*.py"])
        assert all(p.suffix != ".py" for p in result)

    def test_walk_ignore_hidden(self, sample_files: dict[str, Path]) -> None:
        root = sample_files["hello.txt"].parent
        hidden = root / ".hidden"
        hidden.write_text("secret")
        result = walk_directory(root, ignore_hidden=True)
        assert hidden not in result

    def test_walk_nonexistent(self, tmp_path: Path) -> None:
        result = walk_directory(tmp_path / "nope")
        assert result == []


class TestFilterFiles:
    def test_include(self) -> None:
        files = [Path("a.py"), Path("b.txt"), Path("c.py")]
        result = filter_files(files, include=["*.py"])
        assert len(result) == 2

    def test_exclude(self) -> None:
        files = [Path("a.py"), Path("b.txt"), Path("c.py")]
        result = filter_files(files, exclude=["*.txt"])
        assert len(result) == 2


class TestHashFile:
    def test_deterministic(self, tmp_path: Path) -> None:
        f = tmp_path / "data.txt"
        f.write_text("hello world")
        h1 = hash_file(f)
        h2 = hash_file(f)
        assert h1 == h2
        assert len(h1) == 64  # SHA-256 hex digest

    def test_different_content(self, tmp_path: Path) -> None:
        a = tmp_path / "a.txt"
        b = tmp_path / "b.txt"
        a.write_text("aaa")
        b.write_text("bbb")
        assert hash_file(a) != hash_file(b)


class TestAtomicWrite:
    def test_creates_file(self, tmp_path: Path) -> None:
        target = tmp_path / "sub" / "file.txt"
        atomic_write(target, "hello")
        assert target.read_text() == "hello"

    def test_overwrites(self, tmp_path: Path) -> None:
        target = tmp_path / "file.txt"
        atomic_write(target, "first")
        atomic_write(target, "second")
        assert target.read_text() == "second"


class TestSafeDelete:
    def test_delete_file(self, tmp_path: Path) -> None:
        f = tmp_path / "to_delete.txt"
        f.write_text("bye")
        safe_delete(f)
        assert not f.exists()

    def test_delete_dir(self, tmp_path: Path) -> None:
        d = tmp_path / "dir_to_delete"
        d.mkdir()
        (d / "file.txt").write_text("x")
        safe_delete(d)
        assert not d.exists()

    def test_delete_nonexistent(self, tmp_path: Path) -> None:
        with pytest.raises(FilesystemError):
            safe_delete(tmp_path / "nope")


class TestCopyFile:
    def test_copy(self, tmp_path: Path) -> None:
        src = tmp_path / "src.txt"
        src.write_text("content")
        dst = tmp_path / "dst.txt"
        copy_file(src, dst)
        assert dst.read_text() == "content"

    def test_copy_no_overwrite(self, tmp_path: Path) -> None:
        src = tmp_path / "src.txt"
        src.write_text("content")
        dst = tmp_path / "dst.txt"
        dst.write_text("existing")
        with pytest.raises(FilesystemError):
            copy_file(src, dst, overwrite=False)


class TestMoveFile:
    def test_move(self, tmp_path: Path) -> None:
        src = tmp_path / "src.txt"
        src.write_text("data")
        dst = tmp_path / "dst.txt"
        move_file(src, dst)
        assert dst.read_text() == "data"
        assert not src.exists()


class TestFileInfo:
    def test_file(self, tmp_path: Path) -> None:
        f = tmp_path / "test.txt"
        f.write_text("hello")
        info = file_info(f)
        assert info.path == str(f)
        assert info.size > 0
        assert info.is_dir is False

    def test_directory(self, tmp_path: Path) -> None:
        info = file_info(tmp_path)
        assert info.is_dir is True


class TestIsReadableWritable:
    def test_readable(self, tmp_path: Path) -> None:
        f = tmp_path / "r.txt"
        f.write_text("x")
        assert is_readable(f) is True

    def test_not_readable(self, tmp_path: Path) -> None:
        assert is_readable(tmp_path / "nope") is False

    def test_writable(self, tmp_path: Path) -> None:
        assert is_writable(tmp_path / "new.txt") is True


class TestCreateTempDir:
    def test_creates(self) -> None:
        d = create_temp_dir()
        assert d.exists()
        assert d.is_dir()
        d.rmdir()
