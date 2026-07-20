# preonic-cli Documentation

**A modern command-line toolkit for everyday tasks.**

---

## Overview

preonic-cli is a fast, polished command-line toolkit that brings together password
tools, text processing, JSON manipulation, developer utilities, image processing,
system diagnostics, network tools, security auditing, and more — all under one
coherent interface.

### Key Features

- **Fast startup** — minimal dependencies, zero bloat
- **Polished terminal UI** — powered by Rich (tables, colors, progress bars)
- **Consistent UX** — every command follows the same conventions
- **Cross-platform** — Linux, macOS, and Windows
- **Sensible defaults** — works out of the box
- **Extensible** — clean modular architecture with a plugin system
- **Developer-friendly** — strict typing, full test coverage, Ruff-linted
- **JSON output mode** — every command supports `--json` for scriptability

## Quick Start

```bash
# Install
pip install preonic

# Show available commands
preonic --help

# Generate a secure password
preonic password generate --length 24

# Analyze password strength
preonic password strength "MyP@ssw0rd!"

# Pretty-print JSON
echo '{"name":"test"}' | preonic json format

# Transform text
echo -e "c\nb\na" | preonic text sort

# System diagnostics
preonic doctor

# System information
preonic system info
```

## Command Groups

| Group | Description |
|-------|-------------|
| `password` | Generate, analyze, and validate passwords |
| `json` | Format, validate, minify, diff, and query JSON |
| `text` | Count, sort, transform, and clean text |
| `image` | Compress, convert, resize, and inspect images |
| `markdown` | Convert, preview, and analyze Markdown files |
| `dev` | UUID generation, hashing, base64, timestamps, regex |
| `system` | System information, monitoring, and hardware detection |
| `network` | Ping, DNS lookups, port scanning, interfaces |
| `security` | Entropy analysis, hashing, tokens, encryption, auditing |
| `plugins` | Install, list, and manage CLI plugins |
| `help` | Searchable command index with detailed help |

## Global Options

All commands support these flags:

| Flag | Description |
|------|-------------|
| `--version`, `-v` | Show version and exit |
| `--verbose`, `-V` | Enable verbose (debug) output |
| `--quiet`, `-q` | Suppress non-essential output |
| `--json`, `-j` | Output results as JSON |
| `--help` | Show help and exit |

## Documentation Contents

| Document | Description |
|----------|-------------|
| [Installation](installation.md) | Install via pip, from source, shell completion |
| [Configuration](configuration.md) | Config files, environment variables, output modes |
| [Commands](commands.md) | Every command documented with options and examples |
| [Developer Guide](developer-guide.md) | Setup, testing, code style, adding commands |
| [Architecture](architecture.md) | Service layer, CLI layer, registration pattern |
| [Contributing](contributing.md) | How to contribute and PR process |
| [Plugins](plugins.md) | Plugin system overview and API reference |
| [FAQ](faq.md) | Frequently asked questions |
| [Troubleshooting](troubleshooting.md) | Common issues and solutions |
| [Security](security.md) | Security features and best practices |
| [Examples](examples.md) | Real-world usage examples and automation |

## Requirements

- Python 3.12 or later
- Core dependencies: `typer`, `rich`, `pydantic`, `pyyaml`

### Optional Dependencies

| Extra | Packages | Commands |
|-------|----------|----------|
| `[image]` | Pillow | `image` commands |
| `[markdown]` | markdown, python-docx | `markdown` commands |
| `[pdf]` | fpdf2 | `markdown convert --format pdf` |
| `[system]` | psutil | `system` commands |
| `[network]` | dnspython | `network` commands |
| `[security]` | cryptography | `security` commands |
| `[all]` | All of the above | All commands |

## License

MIT License. See [LICENSE](../LICENSE) for details.
