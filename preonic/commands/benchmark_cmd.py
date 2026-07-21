"""Benchmark commands — disk, CPU, memory, and filesystem benchmarks."""

from __future__ import annotations

import contextlib
import json
import os
import tempfile
import time
from pathlib import Path
from typing import Annotated

import typer

from preonic.core.context import get_context
from preonic.formatters.output import console, print_error

app = typer.Typer(
    name="benchmark",
    help="Disk, CPU, memory, and filesystem benchmarks.",
    no_args_is_help=True,
    callback=lambda: None,
)


@app.callback(invoke_without_command=True)
def _main(ctx: typer.Context) -> None:
    if ctx.invoked_subcommand is not None:
        return
    console.print("Use [cyan]'preonic benchmark --help'[/] for available commands.")


@app.command()
def disk(
    ctx: typer.Context,
    size_mb: Annotated[int, typer.Option("--size", "-s", help="Test file size in MB.")] = 100,
    path: Annotated[
        str | None, typer.Option("--path", "-p", help="Directory for test file.")
    ] = None,
) -> None:
    """Benchmark disk read/write speed."""
    obj = get_context(ctx)

    work_dir = Path(path) if path else Path(tempfile.gettempdir())
    test_file = work_dir / "preonic_disk_bench.tmp"

    data_mb = os.urandom(size_mb * 1024 * 1024)

    write_start = time.perf_counter()
    test_file.write_bytes(data_mb)
    write_time = time.perf_counter() - write_start

    read_start = time.perf_counter()
    test_file.read_bytes()
    read_time = time.perf_counter() - read_start

    with contextlib.suppress(OSError):
        test_file.unlink()

    write_speed = size_mb / write_time if write_time > 0 else 0
    read_speed = size_mb / read_time if read_time > 0 else 0

    result = {
        "size_mb": size_mb,
        "write_time_s": round(write_time, 3),
        "read_time_s": round(read_time, 3),
        "write_speed_mbps": round(write_speed, 1),
        "read_speed_mbps": round(read_speed, 1),
    }

    if obj.json_mode:
        console.print(json.dumps(result, indent=2))
        return

    from rich.table import Table

    table = Table(show_header=False, box=None, padding=(0, 2))
    table.add_column("Metric", style="bold cyan")
    table.add_column("Value")

    table.add_row("File Size", f"{size_mb} MB")
    table.add_row("Write Time", f"{write_time:.3f}s")
    table.add_row("Read Time", f"{read_time:.3f}s")
    table.add_row("Write Speed", f"{write_speed:.1f} MB/s")
    table.add_row("Read Speed", f"{read_speed:.1f} MB/s")

    console.print(table)


def _cpu_worker(iterations: int) -> int:
    """CPU benchmark worker (module-level for multiprocessing pickling)."""
    count = 0
    for i in range(iterations):
        count += i * i
    return count


@app.command()
def cpu(
    ctx: typer.Context,
    duration: Annotated[
        int, typer.Option("--duration", "-d", help="Test duration in seconds.")
    ] = 3,
) -> None:
    """Benchmark CPU performance using integer operations."""
    obj = get_context(ctx)

    import multiprocessing

    iterations_per_sec = 5_000_000
    workers = multiprocessing.cpu_count()
    total_iterations = 0

    start = time.perf_counter()
    end_time = start + duration

    pool = multiprocessing.Pool(processes=workers)
    while time.perf_counter() < end_time:
        results = pool.map(_cpu_worker, [iterations_per_sec] * workers)
        total_iterations += sum(results)

    pool.close()
    pool.join()
    elapsed = time.perf_counter() - start

    ops_per_sec = total_iterations / elapsed if elapsed > 0 else 0

    result = {
        "duration_s": round(elapsed, 2),
        "workers": workers,
        "total_operations": total_iterations,
        "ops_per_second": round(ops_per_sec, 0),
    }

    if obj.json_mode:
        console.print(json.dumps(result, indent=2))
        return

    from rich.table import Table

    table = Table(show_header=False, box=None, padding=(0, 2))
    table.add_column("Metric", style="bold cyan")
    table.add_column("Value")

    table.add_row("Duration", f"{elapsed:.2f}s")
    table.add_row("CPU Cores", str(workers))
    table.add_row("Total Operations", f"{total_iterations:,}")
    table.add_row("Operations/sec", f"{ops_per_sec:,.0f}")

    console.print(table)


@app.command()
def memory(
    ctx: typer.Context,
    size_mb: Annotated[int, typer.Option("--size", "-s", help="Block size in MB.")] = 100,
    count: Annotated[int, typer.Option("--count", "-n", help="Number of blocks.")] = 10,
) -> None:
    """Benchmark memory allocation and copy speed."""
    obj = get_context(ctx)

    block = os.urandom(size_mb * 1024 * 1024)
    blocks: list[bytearray] = []

    alloc_start = time.perf_counter()
    for _ in range(count):
        blocks.append(bytearray(block))
    alloc_time = time.perf_counter() - alloc_start

    copy_start = time.perf_counter()
    for b in blocks:
        _ = bytes(b)
    copy_time = time.perf_counter() - copy_start

    total_mb = size_mb * count

    result = {
        "block_size_mb": size_mb,
        "block_count": count,
        "total_mb": total_mb,
        "alloc_time_s": round(alloc_time, 3),
        "copy_time_s": round(copy_time, 3),
        "alloc_speed_mbps": round(total_mb / alloc_time, 1) if alloc_time > 0 else 0,
        "copy_speed_mbps": round(total_mb / copy_time, 1) if copy_time > 0 else 0,
    }

    if obj.json_mode:
        console.print(json.dumps(result, indent=2))
        return

    from rich.table import Table

    table = Table(show_header=False, box=None, padding=(0, 2))
    table.add_column("Metric", style="bold cyan")
    table.add_column("Value")

    table.add_row("Block Size", f"{size_mb} MB")
    table.add_row("Blocks", str(count))
    table.add_row("Total", f"{total_mb} MB")
    table.add_row("Alloc Time", f"{alloc_time:.3f}s")
    table.add_row("Copy Time", f"{copy_time:.3f}s")
    table.add_row("Alloc Speed", f"{total_mb / alloc_time:.1f} MB/s" if alloc_time > 0 else "N/A")
    table.add_row("Copy Speed", f"{total_mb / copy_time:.1f} MB/s" if copy_time > 0 else "N/A")

    console.print(table)


@app.command()
def filesystem(
    ctx: typer.Context,
    path: Annotated[str, typer.Option("--path", "-p", help="Directory to benchmark.")] = ".",
    file_count: Annotated[int, typer.Option("--files", "-f", help="Number of files.")] = 100,
) -> None:
    """Benchmark filesystem metadata operations (create, stat, delete)."""
    from pathlib import Path

    obj = get_context(ctx)
    work_dir = Path(path)

    if not work_dir.is_dir():
        print_error(f"Not a directory: {path}")
        raise typer.Exit(code=1)

    bench_dir = work_dir / ".preonic_fs_bench"
    bench_dir.mkdir(exist_ok=True)

    create_start = time.perf_counter()
    files = []
    for i in range(file_count):
        fp = bench_dir / f"bench_{i}.tmp"
        fp.write_text(f"test data {i}")
        files.append(fp)
    create_time = time.perf_counter() - create_start

    stat_start = time.perf_counter()
    for fp in files:
        fp.stat()
    stat_time = time.perf_counter() - stat_start

    delete_start = time.perf_counter()
    for fp in files:
        fp.unlink()
    delete_time = time.perf_counter() - delete_start

    with contextlib.suppress(OSError):
        bench_dir.rmdir()

    result = {
        "file_count": file_count,
        "create_time_s": round(create_time, 3),
        "stat_time_s": round(stat_time, 3),
        "delete_time_s": round(delete_time, 3),
        "create_ops_per_sec": round(file_count / create_time, 0) if create_time > 0 else 0,
        "stat_ops_per_sec": round(file_count / stat_time, 0) if stat_time > 0 else 0,
        "delete_ops_per_sec": round(file_count / delete_time, 0) if delete_time > 0 else 0,
    }

    if obj.json_mode:
        console.print(json.dumps(result, indent=2))
        return

    from rich.table import Table

    table = Table(show_header=False, box=None, padding=(0, 2))
    table.add_column("Metric", style="bold cyan")
    table.add_column("Value")

    table.add_row("Files", str(file_count))
    table.add_row("Create Time", f"{create_time:.3f}s")
    table.add_row("Stat Time", f"{stat_time:.3f}s")
    table.add_row("Delete Time", f"{delete_time:.3f}s")
    table.add_row("Create ops/s", f"{file_count / create_time:.0f}" if create_time > 0 else "N/A")
    table.add_row("Stat ops/s", f"{file_count / stat_time:.0f}" if stat_time > 0 else "N/A")
    table.add_row("Delete ops/s", f"{file_count / delete_time:.0f}" if delete_time > 0 else "N/A")

    console.print(table)
