# Contributing

Thank you for your interest in contributing to preonic-cli.

## Getting Started

1. Fork the repository on GitHub
2. Clone your fork locally
3. Set up the development environment (see [Developer Guide](developer-guide.md))

```bash
git clone https://github.com/YOUR_USERNAME/preonic-cli.git
cd preonic-cli
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev,image,markdown,pdf,system,network,security]"
```

## Pull Request Process

### 1. Create a Branch

```bash
git checkout -b feature/my-feature
# or
git checkout -b fix/my-bugfix
```

Use descriptive branch names:
- `feature/add-uuid-command` — new feature
- `fix/password-entropy-calculation` — bug fix
- `docs/update-installation` — documentation
- `refactor/extract-service` — refactoring

### 2. Make Your Changes

- Follow the coding standards below
- Write tests for new functionality
- Update documentation if needed

### 3. Run Quality Checks

```bash
# Lint
ruff check preonic tests

# Format
ruff format preonic tests

# Type check
mypy preonic

# Tests
pytest --cov=preonic
```

All checks must pass before submitting a PR.

### 4. Commit

Write clear, descriptive commit messages:

```
Add UUID generation command

- Add dev uuid command with v1/v4 support
- Add DeveloperService.generate_uuid method
- Add tests for UUID generation
```

### 5. Submit the PR

- Fill in the PR description with what changed and why
- Reference any related issues
- Ensure CI passes

## Coding Standards

### Python Style

- Python 3.12+ required
- Use `from __future__ import annotations` in all modules
- All function signatures must have type annotations
- Line length: 100 characters
- Double quotes for strings
- 4-space indentation

### Linting

The project uses Ruff with a strict rule set:

```toml
select = ["E", "W", "F", "I", "N", "UP", "B", "A", "SIM", "TCH", "RUF"]
```

Run `ruff check preonic tests` before committing.

### Type Checking

mypy is configured in strict mode:

```toml
strict = true
disallow_untyped_defs = true
disallow_incomplete_defs = true
```

All new code must pass `mypy preonic` without errors.

### Testing

- Tests go in the `tests/` directory
- Test files are named `test_*.py`
- Test functions are named `test_*`
- Use `pytest` markers for slow, integration, and network tests
- Aim for high test coverage on new code

```python
import pytest
from typer.testing import CliRunner
from preonic.main import cli

runner = CliRunner()

def test_my_command():
    result = runner.invoke(cli, ["mycommand", "arg"])
    assert result.exit_code == 0
    assert "expected output" in result.output

@pytest.mark.slow
def test_slow_operation():
    ...

@pytest.mark.network
def test_network_operation():
    ...
```

## Adding Features

### New Command

1. Create `preonic/commands/mycommand_cmd.py`
2. Define `app = typer.Typer(...)`
3. Add commands with `@app.command()`
4. Register in `preonic/commands/__init__.py`
5. Add services in `preonic/services/` if needed
6. Write tests in `tests/test_mycommand.py`
7. Update `docs/commands.md`

See the [Developer Guide](developer-guide.md) for detailed instructions.

### New Service

1. Create `preonic/services/myservice.py`
2. Use `@staticmethod` methods
3. Raise `CommandError` for errors
4. Return dictionaries or Pydantic models
5. Import lazily in commands

### New Model

1. Create or extend files in `preonic/models/`
2. Use Pydantic `BaseModel`
3. Add to `__all__` if new file

## Reporting Issues

- Use the GitHub issue tracker
- Include Python version, OS, and preonic-cli version
- Provide steps to reproduce
- Include error output

## Code of Conduct

- Be respectful and constructive
- Focus on the code, not the person
- Welcome newcomers and help them learn
