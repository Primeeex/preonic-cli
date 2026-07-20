# still in development, any bugs or problems are upon yourself

# PREONICCLI

**A modern command-line toolkit for everyday tasks.**

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.12+](https://img.shields.io/badge/python-3.12+-blue.svg)](https://www.python.org/downloads/)
[![Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)
[![mypy](https://img.shields.io/badge/mypy-strict-green.svg)](https://mypy-lang.org/)

`preonic cli` is a fast, polished command-line toolkit that brings together password
tools, file organization, developer utilities, system diagnostics, and more — all
under one coherent interface.

## Features

- **Fast startup** — minimal dependencies, zero bloat
- **Polished terminal UI** — powered by Rich (tables, colors, progress bars)
- **Consistent UX** — every command follows the same conventions
- **Cross-platform** — Linux, macOS, and Windows
- **Sensible defaults** — works out of the box
- **Extensible** — clean modular architecture for adding new commands
- **Developer-friendly** — strict typing, full test coverage, Ruff-linted
- **Password tools** — generate secure passwords, analyze strength, calculate entropy
- **JSON processing** — format, validate, minify, diff, sort keys, query by dot-notation
- **Text manipulation** — count, sort, unique, case-convert, clean, trim, dedupe
- **Developer utilities** — UUID generation, hashing, base64, timestamp conversion, regex testing
- **Image processing** — compress, convert, inspect images (optional Pillow)
- **Markdown tools** — convert, preview, analyze Markdown files (optional markdown, python-docx)
- **Plugin system** — discover, install, and manage CLI plugins
- **Advanced help** — searchable command index with detailed help

## Installation

```bash
pip install preonic
```

Or install from source:

```bash
git clone https://github.com/Primeeex/preonic-cli.git
cd preonic-cli
pip install -e ".[dev]"
```

### Requirements

- Python 3.12 or later

### Optional Dependencies

| Extra | Packages | Commands |
|-------|----------|----------|
| `[image]` | `Pillow>=10.0.0` | `image` (compress, convert, info, metadata, batch) |
| `[markdown]` | `markdown>=3.5.0`, `python-docx>=1.0.0` | `markdown` (convert, preview, extract, info) |

## Quick Start

```bash
# Show the banner and available commands
preonic

# Check system health
preonic doctor

# Show system information
preonic info

# Generate a secure password
preonic password generate --length 24

# Analyze password strength
preonic password strength "MyP@ssw0rd!"

# Pretty-print JSON
echo '{"name":"test"}' | preonic json format

# Sort lines of text
echo -e "c\nb\na" | preonic text sort

# Generate a UUID
preonic dev uuid

# Hash a string
preonic dev hash "hello world"

# Get help for any command
preonic --help
preonic password --help
preonic json --help

# Advanced help system
preonic help                     # List all commands
preonic help json                # Detailed help for a command

# Image commands (requires: pip install Pillow)
preonic image info photo.png
preonic image compress photo.png --quality 80

# Markdown commands (requires: pip install markdown python-docx)
preonic markdown info doc.md
echo '# Hello' | preonic markdown convert --format html

# Plugin management
preonic plugins list
preonic plugins install hello --source "print('hello')"
```

## Commands

Run `preonic --help` for the full list.  New groups are added in each stage.

| Category | Group | Subcommands |
|----------|-------|-------------|
| **System** | `doctor` | system health checks |
| | `info` | system information |
| | `version` | show version |
| | `config` | manage configuration |
| | `update` | check for updates |
| | `cache` | manage cache |
| | `completion` | generate shell completions |
| | `diagnostics` | run diagnostics |
| | `banner` | display application banner |
| | `about` | project information |
| **Password** | `password` | `generate`, `strength`, `entropy`, `check` |
| **JSON** | `json` | `format`, `validate`, `minify`, `sort`, `diff`, `query` |
| **Text** | `text` | `count`, `sort`, `unique`, `clean`, `lower`, `upper`, `title`, `camel`, `snake`, `kebab`, `reverse`, `trim`, `dedupe` |
| **Developer** | `dev` | `uuid`, `hash`, `base64`, `timestamp`, `regex`, `gitignore`, `env` |
| **Image** | `image` | `compress`, `convert`, `info`, `metadata`, `batch` |
| **Markdown** | `markdown` | `convert`, `preview`, `extract`, `info` |
| **Plugins** | `plugins` | `list`, `info`, `install`, `remove` |
| **Help** | `help` | command index + detailed help for any command |

## Global Options

```
  --version, -v       Show version and exit
  --verbose, -V       Enable verbose (debug) output
  --quiet, -q         Suppress non-essential output
  --json, -j          Output results as JSON
  --help              Show help and exit
```

## Password Commands

Generate, analyze, and validate passwords.

```
preonic password generate [--length 20] [--count 1] [--no-numbers]
                          [--no-symbols] [--no-uppercase] [--no-lowercase]
                          [--ambiguous] [--pronounceable] [--diceware]
                          [--words 6]

preonic password strength <password>
preonic password entropy <password>
preonic password check <password>
```

| Command | Description |
|---------|-------------|
| `generate` | Generate secure random passwords (standard, pronounceable, or Diceware) |
| `strength` | Analyze password strength with score (0–100), label, and feedback |
| `entropy` | Calculate Shannon entropy in bits |
| `check` | Validate against common rules and patterns |

## JSON Commands

Manipulate JSON data from files or stdin.

```
preonic json format [--file <path>] [--indent 2] [--sort]
preonic json validate [--file <path>]
preonic json minify [--file <path>]
preonic json sort [--file <path>] [--reverse]
preonic json diff <file_a> <file_b>
preonic json query <key> [--file <path>]
```

| Command | Description |
|---------|-------------|
| `format` | Pretty-print JSON with configurable indentation |
| `validate` | Validate JSON and report errors |
| `minify` | Compact JSON (remove whitespace) |
| `sort` | Sort object keys alphabetically |
| `diff` | Show differences between two JSON files |
| `query` | Query JSON by dot-notation key path (e.g. `a.b.c`) |

## Text Commands

Analyze and transform text from files or stdin.

```
preonic text count [--file <path>]
preonic text sort [--file <path>] [--reverse] [--unique] [--ignore-case]
preonic text unique [--file <path>] [--ignore-case]
preonic text clean [--file <path>]
preonic text lower [--file <path>]
preonic text upper [--file <path>]
preonic text title [--file <path>]
preonic text camel [<text>]
preonic text snake [<text>]
preonic text kebab [<text>]
preonic text reverse [--file <path>]
preonic text trim [--file <path>]
preonic text dedupe [--file <path>]
```

| Command | Description |
|---------|-------------|
| `count` | Count characters, words, lines, and bytes |
| `sort` | Sort lines alphabetically |
| `unique` | Remove duplicate lines (preserving order) |
| `clean` | Normalize whitespace (collapse spaces, strip, remove blank lines) |
| `lower` | Convert to lowercase |
| `upper` | Convert to uppercase |
| `title` | Convert to Title Case |
| `camel` | Convert to camelCase |
| `snake` | Convert to snake_case |
| `kebab` | Convert to kebab-case |
| `reverse` | Reverse the text |
| `trim` | Strip leading and trailing whitespace |
| `dedupe` | Remove consecutive duplicate lines |

## Help Command

Searchable, detailed command information.

```
preonic help                      # List all available commands
preonic help json                 # Detailed help for a specific command
preonic --json help               # Machine-readable command index
```

| Command | Description |
|---------|-------------|
| `help` (no arg) | List all commands with descriptions |
| `help <command>` | Show detailed help panel for a command |

## Image Commands

Compress, convert, and inspect images. Requires the optional `image` extra:

```bash
pip install "preonic[image]"
```

```
preonic image info <file>
preonic image compress <file> [--output <path>] [--quality 85]
                           [--max-width <px>] [--max-height <px>]
                           [--overwrite]
preonic image convert <file> <output> [--quality 90] [--overwrite]
preonic image metadata <file>
preonic image batch <files>... [--output-dir <dir>] [--quality 85]
                               [--max-width <px>] [--max-height <px>]
                               [--convert jpg|png|webp] [--overwrite]
```

| Command | Description |
|---------|-------------|
| `info` | Show file format, dimensions, mode, size, and EXIF data |
| `compress` | Reduce file size using quality and optional max dimensions |
| `convert` | Convert between JPG, PNG, and WebP formats |
| `metadata` | Extract all metadata including EXIF tags |
| `batch` | Process multiple images with shared options |

## Markdown Commands

Convert, preview, and analyze Markdown files. Requires the optional `markdown` extra:

```bash
pip install "preonic[markdown]"
```

```
preonic markdown convert [--file <path>] [--output <path>] [--format html|text|docx]
preonic markdown preview [--file <path>] [--lines 10]
preonic markdown extract <file>
preonic markdown info <file>
```

| Command | Description |
|---------|-------------|
| `convert` | Convert Markdown to HTML, plain text, or DOCX |
| `preview` | Show the first N lines of Markdown content |
| `extract` | Extract front matter and metadata from a file |
| `info` | Display word count, heading count, links, code blocks, and more |

## Plugin Commands

Discover, install, and manage lightweight plugins.

Plugins are Python files or packages placed in the system plugin directory
(`~/.local/share/preonic/plugins/` on Linux).

```
preonic plugins list
preonic plugins info <name>
preonic plugins install <name> --source <code_or_path>
preonic plugins remove <name>
```

| Command | Description |
|---------|-------------|
| `list` | Show all installed plugins |
| `info` | Show detailed information about a plugin |
| `install` | Install a plugin from source code or file path |
| `remove` | Remove an installed plugin |

## Developer Commands

Developer utilities for everyday tasks.

```
preonic dev uuid [--version 4] [--count 1]
preonic dev hash [<data>] [--algorithm sha256] [--file <path>] [--list]
preonic dev base64 [<data>] [--decode] [--file <path>]
preonic dev timestamp <value>
preonic dev regex <pattern> --test <string>
preonic dev gitignore <template> [--output <path>]
preonic dev env [<name>] [--sort]
```

| Command | Description |
|---------|-------------|
| `uuid` | Generate UUIDs (v1 or v4) |
| `hash` | Hash data or files (supports any hashlib algorithm) |
| `base64` | Base64 encode or decode |
| `timestamp` | Convert Unix timestamps and ISO 8601 dates |
| `regex` | Test regex patterns against strings |
| `gitignore` | Generate `.gitignore` files from templates (python, node, go, rust, java) |
| `env` | Display environment variables |

## Configuration

`preonic cli` supports YAML-based configuration with multi-source precedence:

**CLI flags > Environment variables > Config file > Built-in defaults**

### Config File Location

| Platform | Path |
|----------|------|
| Linux | `~/.config/preonic/config.yaml` |
| macOS | `~/Library/Application Support/preonic/config.yaml` |
| Windows | `%APPDATA%\preonic\config.yaml` |

### Environment Variables

All environment variables are prefixed with `PREONIC_`. Nested keys use double
underscores:

```bash
export PREONIC_LOGGING__LEVEL=DEBUG
export PREONIC_OUTPUT__JSON=true
```

### Example Config

```yaml
version: 1
logging:
  level: WARNING
  max_size_mb: 10
output:
  color: true
  json: false
update:
  check: true
```

## Global Options

All commands support the following global flags:

| Flag | Description |
|------|-------------|
| `--verbose`, `-V` | Enable verbose (debug) output |
| `--quiet`, `-q` | Suppress non-essential output |
| `--json`, `-j` | Output results as JSON |
| `--version`, `-v` | Print version and exit |

## Development

```bash
# Clone the repository
git clone https://github.com/preonic/preonic-cli.git
cd preonic-cli

# Create a virtual environment
python -m venv .venv
source .venv/bin/activate

# Install in development mode
pip install -e ".[dev]"

# Run the linter
ruff check preonic tests

# Format code
ruff format preonic tests

# Run type checker
mypy preonic

# Run tests
pytest
```

## Architecture

```
preonic/
├── __init__.py          # Package metadata and version
├── __main__.py          # python -m preonic entry point
├── cli.py               # Typer app, root callback, command registration
├── main.py              # Top-level entry point
├── config.py            # Multi-source configuration management
├── log.py               # Logging with Rich integration
├── constants.py         # Application constants
├── exceptions.py        # Exception hierarchy
├── commands/            # Command group modules
├── core/                # Business logic
├── models/              # Pydantic data models
├── formatters/          # Rich output formatting
├── services/            # Service layer
└── utils/               # Shared utilities
    ├── paths.py         # Cross-platform path resolution
    └── system.py        # Platform detection
```

## License

MIT — see [LICENSE](LICENSE) for details.