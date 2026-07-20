# Architecture

Technical architecture of preonic-cli.

## Design Principles

- **Separation of concerns** — CLI layer, service layer, and model layer are independent
- **Lazy imports** — services are imported inside commands to keep startup fast
- **Static services** — no instance state; all methods are `@staticmethod`
- **Consistent output** — every command supports `--json`, `--quiet`, and `--verbose`
- **Typed everything** — strict mypy, Pydantic models, annotated type hints

## Layer Diagram

```
┌─────────────────────────────────────────┐
│              CLI Layer                   │
│   commands/*.py  →  Typer sub-apps      │
│   cli.py          →  Root Typer app     │
├─────────────────────────────────────────┤
│           Application Context           │
│   core/context.py → AppContext          │
│   config.py      → ConfigManager       │
├─────────────────────────────────────────┤
│            Service Layer                │
│   services/*.py  → Business logic      │
│   Static methods, no instance state    │
├─────────────────────────────────────────┤
│             Model Layer                 │
│   models/*.py    → Pydantic models     │
│   results.py, config.py, etc.          │
├─────────────────────────────────────────┤
│           Utility Layer                 │
│   utils/*.py     → Path resolution     │
│   formatters/    → Rich output         │
│   exceptions.py  → Error hierarchy     │
└─────────────────────────────────────────┘
```

## CLI Layer

### Root Application (`cli.py`)

The root Typer application is created in `cli.py` via `create_app()`. It sets up:

- The root callback with global flags (`--version`, `--verbose`, `--quiet`, `--json`)
- Command group registration via `register_all_commands()`
- The ASCII banner display when invoked without a subcommand

### Command Groups (`commands/`)

Each command group is a separate `typer.Typer` instance in its own module:

```python
app = typer.Typer(
    invoke_without_command=True,
    help="Description of the group.",
)
```

Commands are defined as decorated functions:

```python
@app.command()
def my_command(
    ctx: typer.Context,
    arg: Annotated[str, typer.Argument(help="Description.")],
    opt: Annotated[int, typer.Option("--opt", "-o", help="Description.")] = 0,
) -> None:
    """Command docstring (shown in --help)."""
    ...
```

### Command Registration (`commands/__init__.py`)

The `CommandRegistry` class manages adding command groups to the root app:

```python
class CommandRegistry:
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
        self._app.add_typer(group, name=name, help=help_text, hidden=hidden)
        self._registered[name] = help_text or ""
```

The `register_all_commands()` function registers all built-in command groups.
New command groups are added with a single `registry.register()` call.

The `CommandRegistry` also supports a `command()` decorator for lightweight
commands that don't need a full group.

## Application Context (`core/context.py`)

The `AppContext` dataclass bundles all resources a command needs:

```python
@dataclass
class AppContext:
    config: Config
    console: Console
    err_console: Console
    logger: logging.Logger
    verbose: bool
    quiet: bool
    json_mode: bool
    dry_run: bool
    working_dir: Path
    platform_info: PlatformInfo
```

Commands obtain the context via `get_context(ctx)`, which reads flags from
the Typer context and loads the configuration:

```python
@app.command()
def my_cmd(ctx: typer.Context) -> None:
    obj = get_context(ctx)
    if obj.json_mode:
        ...
```

## Service Layer (`services/`)

Services contain all business logic. They are independent of the CLI framework.

### Conventions

- All methods are `@staticmethod` (no instance state)
- Services raise `CommandError` for user-facing failures
- Services return dictionaries, strings, or Pydantic models
- Services are imported lazily inside command functions to keep startup fast

### Example

```python
class PasswordService:
    @staticmethod
    def generate(length: int = 20, ...) -> list[str]:
        ...
        return passwords

    @staticmethod
    def strength(password: str) -> dict[str, Any]:
        ...
        return {"score": 85, "label": "strong", ...}
```

### Lazy Import Pattern

```python
@app.command()
def generate(ctx: typer.Context) -> None:
    from preonic.services.password import PasswordService
    passwords = PasswordService.generate(length=20)
    ...
```

This ensures only the required service is imported, keeping startup fast.

## Model Layer (`models/`)

Pydantic models define the data structures used across the application:

- **`Config`** — Application configuration schema
- **`OperationResult`** — Standard result for command operations
- **`Report`** / **`ReportItem`** — Structured reports with status tracking
- **`FileInfo`** — File metadata
- **`ExitCode`** — Standard exit codes (0=OK, 1=error, 2=misuse, etc.)

### Exit Codes

| Code | Name | Description |
|------|------|-------------|
| 0 | `OK` | Success |
| 1 | `GENERAL_ERROR` | General error |
| 2 | `MISUSE` | Command misuse |
| 3 | `CANNOT_OPEN` | Cannot open file |
| 4 | `DATA_ERROR` | Data format error |
| 5 | `PERMISSION_DENIED` | Permission denied |
| 6 | `CONFIG_ERROR` | Configuration error |
| 130 | `USER_CANCELLED` | User cancelled (Ctrl+C) |

## Error Handling

### Exception Hierarchy

All exceptions inherit from `PreonicError`:

```
PreonicError
├── ConfigError
├── CommandError
├── ValidationError
├── FilesystemError
├── NetworkError
├── ParseError
├── PlatformError
├── SecurityError
└── UserCancelledError
```

Each exception carries an `exit_code` attribute. The top-level error handler
in `cli.py` catches `PreonicError` and exits with the appropriate code.

### Error Output

Errors are printed to stderr via `print_error()`:

```python
from preonic.formatters.output import print_error

print_error("Something went wrong")
# Output: error: Something went wrong (to stderr, in red)
```

## Output Formatting (`formatters/output.py`)

All output goes through Rich's `Console`:

```python
console = Console()       # stdout
err_console = Console(stderr=True)  # stderr
```

Helper functions provide consistent formatting:

| Function | Output | Style |
|----------|--------|-------|
| `print_error(msg)` | stderr | `error: msg` (red) |
| `print_success(msg)` | stdout | `ok: msg` (green) |
| `print_warning(msg)` | stderr | `warn: msg` (yellow) |
| `print_info(msg)` | stdout | `info: msg` (blue) |

### JSON Mode

When `--json` is active, commands bypass Rich formatting and output valid JSON:

```python
obj = get_context(ctx)
if obj.json_mode:
    console.print(json.dumps(result, indent=2))
else:
    # Rich-formatted output
    ...
```

## Configuration System (`config.py`)

The `ConfigManager` singleton manages configuration from multiple sources:

1. **Defaults** — built-in `Config()` with default values
2. **Config file** — `config.yaml` (YAML format)
3. **Environment variables** — `PREONIC_*` with `__` separator for nesting
4. **CLI overrides** — applied via `apply_overrides()`

Resolution: CLI flags > env vars > config file > defaults.

## File System Utilities (`services/filesystem.py`)

Shared file operations used across services:

- `atomic_write()` — Write files atomically (temp + rename)
- `hash_file()` — Compute file hash
- `walk_directory()` — Recursive directory traversal
- `safe_delete()` — Safe file deletion
- `filter_files()` — Filter files by pattern
- `is_readable()` / `is_writable()` — Permission checks

## Path Resolution (`utils/paths.py`)

Cross-platform path resolution following XDG conventions on Linux:

| Function | Linux | macOS | Windows |
|----------|-------|-------|---------|
| `get_config_dir()` | `~/.config/preonic` | `~/Library/Application Support/preonic` | `%APPDATA%\preonic` |
| `get_data_dir()` | `~/.local/share/preonic` | `~/Library/Application Support/preonic` | `%LOCALAPPDATA%\preonic` |
| `get_cache_dir()` | `~/.cache/preonic` | `~/Library/Caches/preonic` | `%LOCALAPPDATA%\preonic` |
| `get_log_dir()` | `~/.local/state/preonic` | `~/Library/Logs/preonic` | `%LOCALAPPDATA%\preonic` |
