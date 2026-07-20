"""Tests for the command registration framework."""

from __future__ import annotations

import typer

from preonic.commands import CommandRegistry


class TestCommandRegistry:
    def test_register_group(self) -> None:
        app = typer.Typer()
        registry = CommandRegistry(app)
        group = typer.Typer()
        group.command(name="test")(lambda: None)
        registry.register("mygroup", group, help_text="My tools")
        assert "mygroup" in registry.registered_groups

    def test_register_single_command(self) -> None:
        app = typer.Typer()
        registry = CommandRegistry(app)

        @registry.command("hello", help_text="Say hello")
        def hello_cmd() -> None:
            pass

        assert len(registry.registered_groups) == 0

    def test_registered_groups_copied(self) -> None:
        app = typer.Typer()
        registry = CommandRegistry(app)
        group = typer.Typer()
        registry.register("g1", group)
        groups = registry.registered_groups
        groups["injected"] = "bad"
        assert "injected" not in registry.registered_groups
