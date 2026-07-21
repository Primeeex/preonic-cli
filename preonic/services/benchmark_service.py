"""Benchmarking service — disk, CPU, memory, and filesystem performance."""

from __future__ import annotations

import os
import shutil
import tempfile
import time
from pathlib import Path
from typing import Any

from preonic.exceptions import CommandError

__all__ = [
    "BenchmarkService",
]


class BenchmarkService:
    """Measure disk, CPU, memory, and filesystem performance."""

    @staticmethod
    def disk(path: str | Path | None = None, size: int = 10) -> dict[str, Any]:
        """Benchmark disk sequential read/write speed.

        Args:
            path: Directory to use for the test file. Defaults to a temp directory.
            size: Test file size in megabytes.
        """
        if size < 1 or size > 1024:
            raise CommandError("Size must be between 1 and 1024 MB.")

        own_dir = path is None
        test_dir = Path(path) if path else Path(tempfile.mkdtemp(prefix="preonic_bench_"))
        test_file = test_dir / "bench_test.bin"
        try:
            data = os.urandom(size * 1024 * 1024)

            # Write benchmark
            start = time.perf_counter()
            test_file.write_bytes(data)
            write_time = time.perf_counter() - start
            write_speed = size / write_time if write_time > 0 else float("inf")

            # Read benchmark
            start = time.perf_counter()
            _ = test_file.read_bytes()
            read_time = time.perf_counter() - start
            read_speed = size / read_time if read_time > 0 else float("inf")
        finally:
            # Cleanup
            test_file.unlink(missing_ok=True)
            if own_dir:
                shutil.rmtree(test_dir, ignore_errors=True)

        return {
            "size_mb": size,
            "write_time_sec": round(write_time, 4),
            "write_speed_mb_sec": round(write_speed, 2),
            "read_time_sec": round(read_time, 4),
            "read_speed_mb_sec": round(read_speed, 2),
        }

    @staticmethod
    def cpu(duration: float = 2.0) -> dict[str, Any]:
        """Benchmark CPU performance using integer and floating-point arithmetic.

        Args:
            duration: How long to run the benchmark in seconds.
        """
        if duration < 0.1 or duration > 30:
            raise CommandError("Duration must be between 0.1 and 30 seconds.")

        # Integer arithmetic benchmark
        int_ops = 0
        start = time.perf_counter()
        while time.perf_counter() - start < duration:
            _ = sum(i * i for i in range(1000))
            int_ops += 1000

        int_elapsed = time.perf_counter() - start

        # Float arithmetic benchmark
        float_ops = 0
        start = time.perf_counter()
        while time.perf_counter() - start < duration:
            _ = sum(i * 1.5 + i / 3.0 for i in range(1000))
            float_ops += 1000

        float_elapsed = time.perf_counter() - start

        # String operations benchmark
        str_ops = 0
        start = time.perf_counter()
        while time.perf_counter() - start < duration:
            s = ""
            for i in range(100):
                s += f"item_{i}"
            _ = s.split("_")
            str_ops += 100

        str_elapsed = time.perf_counter() - start

        return {
            "duration_sec": round(max(int_elapsed, float_elapsed, str_elapsed), 4),
            "integer": {
                "operations": int_ops,
                "time_sec": round(int_elapsed, 4),
                "ops_per_sec": round(int_ops / int_elapsed, 0) if int_elapsed > 0 else 0,
            },
            "float": {
                "operations": float_ops,
                "time_sec": round(float_elapsed, 4),
                "ops_per_sec": round(float_ops / float_elapsed, 0) if float_elapsed > 0 else 0,
            },
            "string": {
                "operations": str_ops,
                "time_sec": round(str_elapsed, 4),
                "ops_per_sec": round(str_ops / str_elapsed, 0) if str_elapsed > 0 else 0,
            },
        }

    @staticmethod
    def memory(size: int = 64) -> dict[str, Any]:
        """Benchmark memory allocation and access speed.

        Args:
            size: Amount of memory to allocate in megabytes.
        """
        if size < 1 or size > 1024:
            raise CommandError("Size must be between 1 and 1024 MB.")

        # Sequential write
        start = time.perf_counter()
        data = bytearray(size * 1024 * 1024)
        for i in range(0, len(data), 4096):
            data[i] = 0xFF
        write_time = time.perf_counter() - start

        # Sequential read
        start = time.perf_counter()
        _ = sum(data[i] for i in range(0, len(data), 4096))
        read_time = time.perf_counter() - start

        # Random access
        import random

        indices = [random.randint(0, len(data) - 1) for _ in range(100000)]
        start = time.perf_counter()
        for idx in indices:
            data[idx] = 0xAA
        random_time = time.perf_counter() - start

        del data

        return {
            "size_mb": size,
            "sequential_write_sec": round(write_time, 4),
            "sequential_read_sec": round(read_time, 4),
            "random_access_sec": round(random_time, 4),
            "sequential_write_speed_mb_sec": round(size / write_time, 2) if write_time > 0 else 0,
            "sequential_read_speed_mb_sec": round(size / read_time, 2) if read_time > 0 else 0,
        }

    @staticmethod
    def filesystem(path: str | Path | None = None) -> dict[str, Any]:
        """Benchmark common filesystem operations (create, stat, list, delete).

        Args:
            path: Directory to run the benchmark in. Uses a temp dir if None.
        """
        test_dir = Path(path) if path else Path(tempfile.mkdtemp(prefix="preonic_fs_bench_"))
        file_count = 1000

        # Create files
        start = time.perf_counter()
        for i in range(file_count):
            (test_dir / f"bench_{i:05d}.txt").write_text(f"benchmark data {i}\n" * 10)
        create_time = time.perf_counter() - start

        # Stat files
        start = time.perf_counter()
        for i in range(file_count):
            (test_dir / f"bench_{i:05d}.txt").stat()
        stat_time = time.perf_counter() - start

        # List directory
        start = time.perf_counter()
        for _ in range(100):
            _ = list(test_dir.iterdir())
        list_time = time.perf_counter() - start

        # Read files
        start = time.perf_counter()
        for i in range(file_count):
            (test_dir / f"bench_{i:05d}.txt").read_text()
        read_time = time.perf_counter() - start

        # Delete files
        start = time.perf_counter()
        for i in range(file_count):
            (test_dir / f"bench_{i:05d}.txt").unlink()
        delete_time = time.perf_counter() - start

        if path is None:
            shutil.rmtree(test_dir, ignore_errors=True)

        return {
            "file_count": file_count,
            "create": {
                "time_sec": round(create_time, 4),
                "files_per_sec": round(file_count / create_time, 0) if create_time > 0 else 0,
            },
            "stat": {
                "time_sec": round(stat_time, 4),
                "files_per_sec": round(file_count / stat_time, 0) if stat_time > 0 else 0,
            },
            "list": {
                "time_sec": round(list_time, 4),
                "iterations": 100,
                "listings_per_sec": round(100 / list_time, 0) if list_time > 0 else 0,
            },
            "read": {
                "time_sec": round(read_time, 4),
                "files_per_sec": round(file_count / read_time, 0) if read_time > 0 else 0,
            },
            "delete": {
                "time_sec": round(delete_time, 4),
                "files_per_sec": round(file_count / delete_time, 0) if delete_time > 0 else 0,
            },
        }
