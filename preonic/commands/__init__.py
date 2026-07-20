"""Plugin-ready command registration framework.

Provides :class:`CommandRegistry` for adding command groups with minimal
boilerplate.  Future stages register a group in two lines::

    from preonic.commands import CommandRegistry
    registry = CommandRegistry(app)
    registry.register("password", password_app, help_text="Password generation tools")
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from preonic.commands.about_cmd import app as about_app
from preonic.commands.banner_cmd import app as banner_app
from preonic.commands.benchmark_cmd import app as benchmark_app
from preonic.commands.cache_cmd import app as cache_app
from preonic.commands.completion_cmd import app as completion_app
from preonic.commands.config_cmd import app as config_app
from preonic.commands.decode_cmd import app as decode_app
from preonic.commands.dev_cmd import app as dev_app
from preonic.commands.diagnostics_cmd import app as diagnostics_app
from preonic.commands.diff_cmd import app as diff_app
from preonic.commands.doctor_cmd import app as doctor_app
from preonic.commands.encode_cmd import app as encode_app
from preonic.commands.env_cmd import app as env_app
from preonic.commands.hash_cmd import app as hash_app
from preonic.commands.help_cmd import app as help_app
from preonic.commands.image_cmd import app as image_app
from preonic.commands.info_cmd import app as info_app
from preonic.commands.json_cmd import app as json_app
from preonic.commands.markdown_cmd import app as markdown_app
from preonic.commands.network_cmd import app as network_app
from preonic.commands.password_cmd import app as password_app
from preonic.commands.plugins_cmd import app as plugins_app
from preonic.commands.qr_cmd import app as qr_app
from preonic.commands.random_cmd import app as random_app
from preonic.commands.security_cmd import app as security_app
from preonic.commands.system_cmd import app as system_app
from preonic.commands.text_cmd import app as text_app
from preonic.commands.time_cmd import app as time_app
from preonic.commands.update_cmd import app as update_app
from preonic.commands.uuid_cmd import app as uuid_app
from preonic.commands.version_cmd import app as version_app

if TYPE_CHECKING:
    from collections.abc import Callable

    import typer

_registry: CommandRegistry | None = None


def get_registry() -> CommandRegistry:
    """Return the active command registry.

    Populated after :func:`register_all_commands` has been called.
    """
    if _registry is None:
        raise RuntimeError("register_all_commands must be called first.")
    return _registry


__all__ = [
    "CommandRegistry",
    "about_app",
    "banner_app",
    "benchmark_app",
    "cache_app",
    "completion_app",
    "config_app",
    "decode_app",
    "dev_app",
    "diagnostics_app",
    "diff_app",
    "doctor_app",
    "encode_app",
    "env_app",
    "hash_app",
    "help_app",
    "image_app",
    "info_app",
    "json_app",
    "markdown_app",
    "network_app",
    "password_app",
    "plugins_app",
    "qr_app",
    "random_app",
    "register_all_commands",
    "security_app",
    "system_app",
    "text_app",
    "time_app",
    "update_app",
    "uuid_app",
    "version_app",
]


class CommandRegistry:
    """Manages registration of command groups on the root Typer app."""

    def __init__(self, app: typer.Typer) -> None:
        self._app = app
        self._registered: dict[str, str] = {}

    def register(
        self,
        name: str,
        group: typer.Typer,
        *,
        help_text: str | None = None,
        hidden: bool = False,
    ) -> None:
        """Add a Typer sub-application as a named command group.

        Parameters
        ----------
        name:
            The CLI name for the group (e.g. ``"password"``).
        group:
            A :class:`typer.Typer` instance containing the group's commands.
        help_text:
            Help text shown in the root ``--help`` output.
        hidden:
            When ``True``, the group is hidden from ``--help``.
        """
        self._app.add_typer(group, name=name, help=help_text, hidden=hidden)
        self._registered[name] = help_text or ""

    def command(
        self,
        name: str | None = None,
        *,
        help_text: str | None = None,
    ) -> Callable[..., None]:
        """Decorator that registers a single command on the root app.

        Intended for lightweight commands that don't warrant a full group::

            @registry.command("version", help_text="Show version")
            def version_cmd() -> None:
                print(__version__)
        """
        return self._app.command(name=name, help=help_text)

    @property
    def registered_groups(self) -> dict[str, str]:
        return dict(self._registered)


def register_all_commands(app: typer.Typer) -> None:
    """Register all built-in command groups on the given Typer app."""
    registry = CommandRegistry(app)
    registry.register("about", about_app, help_text="Show project information")
    registry.register(
        "benchmark", benchmark_app, help_text="Disk, CPU, memory, and filesystem benchmarks"
    )
    registry.register("banner", banner_app, help_text="Display the application banner")
    registry.register("cache", cache_app, help_text="Manage cache")
    registry.register("completion", completion_app, help_text="Generate shell completions")
    registry.register("config", config_app, help_text="Manage configuration")
    registry.register("decode", decode_app, help_text="Decode base64, URL, and hex strings")
    registry.register("dev", dev_app, help_text="Developer utilities")
    registry.register("diagnostics", diagnostics_app, help_text="Run diagnostics")
    registry.register("diff", diff_app, help_text="Compare text, JSON files, and directories")
    registry.register("doctor", doctor_app, help_text="Check system health")
    registry.register("encode", encode_app, help_text="Encode text to base64, URL, and hex")
    registry.register("env", env_app, help_text="List, search, and export environment variables")
    registry.register("hash", hash_app, help_text="Hash text and files, verify checksums")
    registry.register("help", help_app, help_text="Show detailed help for any command")
    registry.register("image", image_app, help_text="Compress, convert, and inspect images")
    registry.register("info", info_app, help_text="Display system information")
    registry.register("json", json_app, help_text="JSON processing tools")
    registry.register("markdown", markdown_app, help_text="Convert, preview, and analyze Markdown")
    registry.register(
        "network", network_app, help_text="Network diagnostics: ping, DNS, ports, interfaces"
    )
    registry.register("password", password_app, help_text="Password generation tools")
    registry.register("plugins", plugins_app, help_text="Manage preonic plugins")
    registry.register("qr", qr_app, help_text="Generate and decode QR codes")
    registry.register(
        "random", random_app, help_text="Generate random numbers, strings, bytes, and colors"
    )
    registry.register(
        "security",
        security_app,
        help_text="Security tools: entropy, hash, tokens, encryption, audit",
    )
    registry.register(
        "system", system_app, help_text="System information, monitoring, and hardware detection"
    )
    registry.register("text", text_app, help_text="Text processing tools")
    registry.register(
        "time", time_app, help_text="Time utilities: current time, timestamps, timezones, countdown"
    )
    registry.register("update", update_app, help_text="Check for updates")
    registry.register("uuid", uuid_app, help_text="Generate UUIDs (v1, v4, v5)")
    registry.register("version", version_app, help_text="Show version information")

    global _registry
    _registry = registry
