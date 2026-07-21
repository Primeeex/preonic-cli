"""Cache management commands."""

from __future__ import annotations

import json
from typing import Annotated

import typer

from preonic.core.context import get_context
from preonic.formatters.output import console, print_error, print_info, print_success
from preonic.utils.formatting import format_bytes

app = typer.Typer(help="Manage the preonic cache directory.")


@app.command()
def info(
    ctx: typer.Context,
) -> None:
    """Show detailed cache information."""
    from preonic.services.cache import CacheService

    obj = get_context(ctx)
    data = CacheService.info()

    if obj.json_mode:
        console.print(json.dumps(data, indent=2, default=str))
    else:
        from preonic.formatters.panels import build_key_value_panel

        items = {
            "Path": data["path"],
            "Exists": str(data["exists"]),
            "Total size": format_bytes(data["total_size"]) if data["exists"] else "N/A",
            "Files": str(data["file_count"]),
            "Directories": str(data["directory_count"]),
        }
        if data.get("oldest_file"):
            items["Oldest"] = data["oldest_file"]
        if data.get("newest_file"):
            items["Newest"] = data["newest_file"]

        panel = build_key_value_panel(items, title="[bold]Cache Information[/]")
        console.print(panel)


@app.command()
def clear(
    ctx: typer.Context,
    force: Annotated[bool, typer.Option("--force", "-f", help="Skip confirmation prompt.")] = False,
) -> None:
    """Clear all cached files."""
    from preonic.services.cache import CacheService
    from preonic.utils.commands import confirm_prompt

    obj = get_context(ctx)

    if not force and not confirm_prompt("Clear all cached files?"):
        console.print("Cancelled.")
        raise typer.Exit()

    count = CacheService.clear()

    if obj.json_mode:
        console.print(json.dumps({"cleared": count}, indent=2))
    else:
        print_success(f"Cleared {count} cached item(s)")


@app.command()
def path(
    ctx: typer.Context,
) -> None:
    """Show the cache directory path."""
    from preonic.services.cache import CacheService

    obj = get_context(ctx)
    cache_path = str(CacheService.cache_dir())

    if obj.json_mode:
        console.print(json.dumps({"path": cache_path}, indent=2))
    else:
        console.print(cache_path)


@app.command()
def stats(
    ctx: typer.Context,
) -> None:
    """Show cache statistics."""
    from preonic.services.cache import CacheService

    obj = get_context(ctx)
    data = CacheService.stats()

    if obj.json_mode:
        console.print(json.dumps(data, indent=2))
    else:
        print_info(f"Cache size: [bold]{data['total_size_human']}[/]")
        print_info(f"Files: [bold]{data['file_count']}[/]")
        print_info(f"Directories: [bold]{data['directory_count']}[/]")


@app.command()
def verify(
    ctx: typer.Context,
) -> None:
    """Verify cache integrity."""
    from preonic.services.cache import CacheService

    obj = get_context(ctx)
    issues = CacheService.verify()

    if obj.json_mode:
        console.print(json.dumps({"issues": issues, "healthy": len(issues) == 0}, indent=2))
    elif not issues:
        print_success("Cache is healthy")
    else:
        print_error(f"Found {len(issues)} issue(s):")
        for issue in issues:
            console.print(f"  [red]{issue['path']}[/] — {issue['issue']}")
        raise typer.Exit(code=1)


@app.command()
def clean(
    ctx: typer.Context,
    expired: Annotated[
        bool, typer.Option("--expired", help="Only delete entries older than 7 days.")
    ] = False,
    all_cache: Annotated[
        bool, typer.Option("--all", help="Delete entire cache directory contents.")
    ] = False,
) -> None:
    """Clean cache entries selectively or entirely."""
    import time

    from preonic.utils.paths import get_cache_dir

    obj = get_context(ctx)
    cache_dir = get_cache_dir()

    if not cache_dir.exists():
        if obj.json_mode:
            console.print(json.dumps({"deleted_count": 0, "deleted_size": 0}, indent=2))
        else:
            print_info("Cache directory does not exist — nothing to clean.")
        return

    if all_cache:
        total_size = 0
        count = 0
        for entry in list(cache_dir.iterdir()):
            try:
                if entry.is_dir():
                    for f in entry.rglob("*"):
                        if f.is_file():
                            total_size += f.stat().st_size
                    import shutil

                    shutil.rmtree(entry)
                else:
                    total_size += entry.stat().st_size
                    entry.unlink()
                count += 1
            except OSError:
                pass

        if obj.json_mode:
            console.print(
                json.dumps(
                    {
                        "deleted_count": count,
                        "deleted_size": total_size,
                        "deleted_size_human": format_bytes(total_size),
                    },
                    indent=2,
                )
            )
        else:
            print_success(f"Cleaned {count} item(s) ({format_bytes(total_size)})")
        return

    if expired:
        threshold = time.time() - (7 * 86400)
        total_size = 0
        count = 0
        for entry in cache_dir.rglob("*"):
            if entry.is_file():
                try:
                    if entry.stat().st_mtime < threshold:
                        total_size += entry.stat().st_size
                        entry.unlink()
                        count += 1
                except OSError:
                    pass

        # Remove empty directories
        for entry in reversed(list(cache_dir.rglob("*"))):
            if entry.is_dir():
                try:
                    if not any(entry.iterdir()):
                        entry.rmdir()
                except OSError:
                    pass

        if obj.json_mode:
            console.print(
                json.dumps(
                    {
                        "deleted_count": count,
                        "deleted_size": total_size,
                        "deleted_size_human": format_bytes(total_size),
                    },
                    indent=2,
                )
            )
        else:
            if count:
                print_success(f"Cleaned {count} expired item(s) ({format_bytes(total_size)})")
            else:
                print_info("No expired cache entries found.")
        return

    print_info("Specify --expired or --all to clean cache.")
