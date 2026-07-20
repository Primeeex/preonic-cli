# Contributing to preonic-cli

Thanks for your interest in contributing! Here's how to get started.

## Setup

```bash
git clone https://github.com/Primeeex/preonic-cli.git
cd preonic-cli
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

## Coding Standards

- **Linting**: All code must pass `ruff check preonic/ tests/`
- **Formatting**: All code must pass `ruff format --check preonic/ tests/`
- **Type checking**: All code must pass `mypy preonic/`
- **Line length**: 100 characters max

Run all checks before committing:

```bash
ruff check preonic/ tests/
ruff format --check preonic/ tests/
mypy preonic/
pytest tests/
```

## Testing

- Add tests for new features and bug fixes in `tests/`
- Run `pytest tests/ -v` to execute the test suite
- Aim for clear, descriptive test names

## Pull Request Process

1. Create a feature branch from `main`
2. Make your changes following the coding standards above
3. Add or update tests as needed
4. Run the full check suite and ensure everything passes
5. Open a pull request with a clear description of the changes
6. Reference any related issues

## Commit Messages

Use clear, descriptive commit messages:

- `feat: add new password strength algorithm`
- `fix: resolve config loading on Windows`
- `docs: update installation instructions`
- `refactor: simplify text sorting logic`

## Signed Commits

Please sign your commits with `git commit -s` to indicate you agree to the
Developer Certificate of Origin (DCO).

```bash
git commit -s -m "feat: your message here"
```

## Questions?

Message me in any app and i will answer ASAP.
