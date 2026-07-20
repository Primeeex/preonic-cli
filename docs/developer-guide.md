# Developer Guide

Guide for developers working on preonic-cli.

## Setting Up the Development Environment

### Prerequisites

- Python 3.12 or later
- Git

### Clone and Install

```bash
git clone https://github.com/Primeeex/preonic-cli.git
cd preonic-cli
python -m venv .venv
source .venv/bin/activate  # Linux/macOS
# .venv\Scripts\activate   # Windows

pip install -e ".[dev,image,markdown,pdf,system,network,security]"
```

### Verify Setup

```bash
preonic --version
preonic doctor
```

## Project Structure

```
preonic/
├── __init__.py              # Package metadata and version
├── __main__.py              # python -m preonic entry point
├── cli.py                   # Typer app, root callback, command registration
├── main.py                  # Top-level entry point
├── config.py                # Multi-source configuration management
├── log.py                   # Logging with Rich integration
├── constants.py             # Application constants
├── exceptions.py            # Exception hierarchy
├── commands/                # Command group modules (Typer sub-apps)
│   ├── __init__.py          # CommandRegistry and register_all_commands
│   ├── password_cmd.py      # Password commands
│   ├── json_cmd.py          # JSON commands
│   ├── text_cmd.py          # Text commands
│   ├── image_cmd.py         # Image commands
│   ├── markdown_cmd.py      # Markdown commands
│   ├── dev_cmd.py           # Developer utility commands
│   ├── system_cmd.py        # System commands
│   ├── network_cmd.py       # Network commands
│   ├── security_cmd.py      # Security commands
│   ├── plugins_cmd.py       # Plugin management commands
│   ├── help_cmd.py          # Advanced help command
│   ├── doctor_cmd.py        # System health checks
│   └── ...                  # Other command modules
├── core/                    # Business logic and context
│   └── context.py           # AppContext dataclass
├── models/                  # Pydantic data models
│   ├── config.py            # Configuration model
│   ├── results.py           # OperationResult, Report, ExitCode
│   └── diagnostics.py       # Diagnostic models
├── formatters/              # Rich output formatting
│   └── output.py            # console, print_error, print_success, etc.
├── services/                # Service layer (business logic)
│   ├── password.py          # PasswordService
│   ├── json_service.py      # JsonService
│   ├── text_service.py      # TextService
│   ├── image_service.py     # ImageService
│   ├── markdown_service.py  # MarkdownService
│   ├── developer.py         # DeveloperService
│   ├── system_service.py    # SystemService
│   ├── network_service.py   # NetworkService
│   ├── security_service.py  # SecurityService
│   ├── encryption_service.py # EncryptionService
│   ├── plugin.py            # PluginService
│   ├── configuration.py     # ConfigurationService
│   ├── cache.py             # CacheService
│   ├── diagnostics.py       # DiagnosticService
│   ├── audit_service.py     # AuditService
│   ├── filesystem.py        # File system utilities
│   └── ...
└── utils/                   # Shared utilities
    ├── paths.py             # Cross-platform path resolution
    └── system.py            # Platform detection
```

## Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=preonic --cov-report=term-missing

# Run specific test file
pytest tests/test_password.py

# Run specific test
pytest tests/test_password.py::test_generate_length

# Run tests by marker
pytest -m "not slow"
pytest -m "not network"
```

### Test Markers

| Marker | Description |
|--------|-------------|
| `slow` | Tests that take a long time |
| `integration` | Integration tests |
| `network` | Tests requiring network access |

## Code Style

### Linting

```bash
# Check for lint errors
ruff check preonic tests

# Auto-fix lint errors
ruff check --fix preonic tests

# Format code
ruff format preonic tests

# Check formatting without changes
ruff format --check preonic tests
```

### Type Checking

```bash
# Run mypy (strict mode)
mypy preonic
```

The project uses strict mypy configuration. All functions must have type annotations.

### Code Conventions

- **Line length**: 100 characters (handled by formatter)
- **Quotes**: Double quotes
- **Indentation**: 4 spaces
- **Imports**: Sorted by isort via Ruff
- **Type annotations**: Required for all function signatures
- **Docstrings**: Required for public modules, classes, and functions

## Adding a New Command

### Step 1: Create the Command Module

Create a new file in `preonic/commands/`:

```python
"""My new command group."""

from __future__ import annotations

from typing import Annotated

import typer

from preonic.core.context import get_context
from preonic.formatters.output import console, print_error, print_success

app = typer.Typer(
    invoke_without_command=True,
    help="Description of my command group.",
)


@app.callback(invoke_without_command=True)
def _main(ctx: typer.Context) -> None:
    if ctx.invoked_subcommand is not None:
        return
    console.print("Use [cyan]'preonic mycommand --help'[/] for available commands.")


@app.command()
def my_subcommand(
    ctx: typer.Context,
    name: Annotated[str, typer.Argument(help="A required argument.")],
    verbose: Annotated[bool, typer.Option("--verbose", "-v", help="Verbose output.")] = False,
) -> None:
    """Description of this subcommand."""
    obj = get_context(ctx)

    if obj.json_mode:
        import json
        console.print(json.dumps({"result": "value"}, indent=2))
    else:
        print_success(f"Hello, {name}!")
```

### Step 2: Register the Command

In `preonic/commands/__init__.py`:

```python
from preonic.commands.mycommand_cmd import app as mycommand_app
```

Add to `__all__` and `register_all_commands`:

```python
registry.register("mycommand", mycommand_app, help_text="My new command group")
```

### Step 3: Add Services (if needed)

If your command requires business logic, create a service:

```python
"""My service."""

from __future__ import annotations


class MyService:
    """Handles business logic for my command."""

    @staticmethod
    def do_something(data: str) -> dict[str, str]:
        return {"result": data.upper()}
```

### Step 4: Write Tests

Create `tests/test_mycommand.py`:

```python
"""Tests for mycommand commands."""

from typer.testing import CliRunner

from preonic.main import cli

runner = CliRunner()


def test_my_subcommand():
    result = runner.invoke(cli, ["mycommand", "my-subcommand", "world"])
    assert result.exit_code == 0
    assert "Hello, world!" in result.output
```

## Adding a New Service

Services contain business logic and are independent of the CLI layer.

### Service Pattern

```python
"""Service for X operations."""

from __future__ import annotations

from preonic.exceptions import CommandError


class XService:
    """Static service class for X operations."""

    @staticmethod
    def operation(param: str) -> dict[str, str]:
        """Perform an operation and return structured results."""
        if not param:
            raise CommandError("Parameter is required")

        result = _process(param)
        return {"status": "ok", "data": result}


def _process(param: str) -> str:
    """Internal helper function."""
    return param.strip().lower()
```

### Conventions

- Services use `@staticmethod` methods (no instance state)
- Raise `CommandError` for user-facing errors
- Return dictionaries or Pydantic models
- Import services lazily in commands to keep startup fast

## Error Handling

### Exception Hierarchy

```
PreonicError (base)
├── ConfigError          # Configuration failures
├── CommandError         # Command execution failures
├── ValidationError      # Input validation failures
├── FilesystemError      # File system operation failures
├── NetworkError         # Network-related failures
├── ParseError           # Input parsing failures
├── PlatformError        # Unsupported platform
├── SecurityError        # Permission/security violations
└── UserCancelledError   # User explicitly cancelled
```

### Usage in Commands

```python
from preonic.exceptions import CommandError

@app.command()
def my_command(ctx: typer.Context) -> None:
    obj = get_context(ctx)
    try:
        result = MyService.do_something()
    except CommandError as exc:
        print_error(str(exc))
        raise typer.Exit(code=1) from exc
```

## Configuration

### Config Model

The configuration is defined as a Pydantic model in `preonic/models/config.py`.
The `ConfigManager` singleton in `preonic/config.py` handles loading, merging,
and persisting configuration from multiple sources.

### Accessing Configuration

```python
from preonic.config import load_config

config = load_config().config
level = config.logging.level
```

## Building and Distribution

```bash
# Build the package
python -m build

# Upload to PyPI
twine upload dist/*
```
