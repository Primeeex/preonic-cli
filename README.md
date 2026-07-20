<div align="center">

# PREONIC-CLI

**Your Terminal, Supercharged.**

A fast, extensible command-line toolkit that brings password tools, text
processing, JSON manipulation, developer utilities, image processing, network
diagnostics, security auditing, and more — all under one coherent interface.

[![Build Status](https://img.shields.io/github/actions/workflow/status/Primeeex/preonic-cli/ci.yml?branch=main&label=build)](https://github.com/Primeeex/preonic-cli/actions)
[![Python 3.12+](https://img.shields.io/badge/python-3.12%20%7C%203.13-blue.svg)](https://www.python.org/downloads/)
[![PyPI version](https://img.shields.io/pypi/v/preonic)](https://pypi.org/project/preonic/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![GitHub stars](https://img.shields.io/github/stars/Primeeex/preonic-cli)](https://github.com/Primeeex/preonic-cli)

</div>

---

```
$ preonic

  ╔══════════════════════════════════════════════════════════╗
  ║                     PREONIC CLI v1.0.0                  ║
  ║              Your Terminal, Supercharged                ║
  ╚══════════════════════════════════════════════════════════╝

  Toolkits
  ────────────────────────────────────────────────
  password      Generate, analyze, and validate passwords
  json          Format, validate, minify, diff, and query JSON
  text          Count, sort, transform, and clean text
  dev           UUIDs, hashing, base64, timestamps, regex
  image         Compress, convert, resize, and inspect images
  markdown      Convert, preview, and analyze Markdown files
  network       Ping, DNS lookups, IP, and interface info
  security      Entropy analysis, hashing, tokens, encryption
  system        Hardware info, resource monitoring, processes
  benchmark     Disk, CPU, memory, and filesystem benchmarks
  uuid          Generate UUIDs (v1, v4, v5)
  hash          Hash text and files with multiple algorithms
  encode        Base64, URL, and hex encoding/decoding
  random        Numbers, strings, bytes, and colors
  qr            Generate and decode QR codes
  diff          Text, JSON, and directory diffs
  env           List, search, export, and compare env vars
  time          Date/time formatting, timezones, countdowns
  plugins       Install and manage CLI plugins

  Run 'preonic help' for a full command index.
```

---

## Features

| Toolkit | Capabilities |
|---------|-------------|
| **Password** | Cryptographically secure generation, strength scoring, Shannon entropy, Diceware |
| **JSON** | Pretty-print, validate, minify, deep diff, dot-notation query, key sorting |
| **Text** | Character/word/line counts, 12 case conversions, dedup, clean, sort, unique |
| **Developer** | UUIDs (v1/v4/v5), hashing (any hashlib algo), base64, timestamps, regex, `.gitignore` generation |
| **Image** | Compress, convert, resize, EXIF metadata, batch processing *(requires `Pillow`)* |
| **Markdown** | Convert to HTML/text/DOCX/PDF, Rich-rendered preview, reading time, stats *(optional extras)* |
| **Network** | ICMP ping, DNS lookups (A/AAAA/MX/TXT/NS), local & public IP, interface inspection |
| **Security** | Entropy analysis, SHA-256 hashing, HMAC verification, Fernet encryption, secret scanning, permission auditing |
| **System** | OS/CPU/RAM/GPU/disk info, real-time resource monitoring, process listing |
| **Benchmark** | Disk R/W speed, CPU perf, memory allocation, filesystem ops |
| **UUID** | Time-based (v1), random (v4), namespace (v5), batch generation |
| **Hash** | Multi-algorithm hashing for text and files, HMAC verification |
| **Encode** | Base64, URL percent-encoding, hex encoding and decoding |
| **Random** | Numbers, strings, bytes, colors (hex/RGB/HSL) |
| **QR** | QR code generation and decoding from images |
| **Diff** | Line-by-line text diff, structured JSON diff, recursive directory diff |
| **Environment** | List, search, export, and compare environment variables |
| **Time** | Current time, Unix timestamps, timezone conversion, countdown timers |
| **Plugins** | Discover, install, and manage CLI extensions |

**Design principles:** minimal dependencies, polished Rich terminal UI, consistent
conventions across every command, cross-platform support, strict typing, and a
plugin architecture for extensibility.

---

## Installation

### From PyPI

```bash
pip install preonic
```

### Recommended: pipx

```bash
pipx install preonic
```

### From Source

```bash
git clone https://github.com/Primeeex/preonic-cli.git
cd preonic-cli
pip install -e ".[dev]"
```

### Requirements

- **Python 3.12+** (CPython 3.12 or 3.13)

### Optional Extras

| Extra | Install | What you get |
|-------|---------|-------------|
| `image` | `pip install "preonic[image]"` | `image` toolkit (compress, convert, resize, batch) |
| `markdown` | `pip install "preonic[markdown]"` | `markdown` toolkit (convert, preview, stats) |
| `pdf` | `pip install "preonic[pdf]"` | PDF export via `markdown convert --format pdf` |
| `system` | `pip install "preonic[system]"` | Extended `system` toolkit (psutil-based monitoring) |
| `network` | `pip install "preonic[network]"` | `network` toolkit (DNS, ping, interfaces) |
| `security` | `pip install "preonic[security]"` | `security` toolkit (Fernet encryption, HMAC) |
| `all` | `pip install "preonic[all]"` | Everything above |

---

## Quick Start

```bash
# Generate a secure 32-character password
preonic password generate --length 32

# Check password strength
preonic password strength "correct-horse-battery-staple"

# Pretty-print JSON from stdin
echo '{"name":"test","version":1}' | preonic json format

# Query nested JSON
echo '{"a":{"b":{"c":42}}}' | preonic json query a.b.c

# Sort and deduplicate lines
echo -e "banana\napple\nbanana\ncherry" | preonic text sort | preonic text unique

# Convert text to kebab-case
preonic text kebab "Hello World"

# Generate a UUID v4
preonic uuid v4

# Hash a file with SHA-256
preonic hash file --algorithm sha256 ./myfile.txt

# Base64 encode a string
preonic encode base64 "Hello, World!"

# Check system health
preonic doctor

# Get comprehensive system info
preonic system info

# Ping a host
preonic network ping google.com

# Find your public IP
preonic network ip public

# Run a disk benchmark
preonic benchmark disk

# List installed plugins
preonic plugins list
```

---

## Configuration

preonic-cli uses YAML-based configuration with layered precedence:

```
CLI flags  >  Environment variables  >  Config file  >  Built-in defaults
```

### Config File Locations

| Platform | Path |
|----------|------|
| Linux | `~/.config/preonic/config.yaml` |
| macOS | `~/Library/Application Support/preonic/config.yaml` |
| Windows | `%APPDATA%\preonic\config.yaml` |

### Environment Variables

All environment variables use the `PREONIC_` prefix. Nested keys use double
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

### JSON Output

Every command supports `--json` (`-j`) for machine-readable output, making
`preonic` easy to compose in scripts:

```bash
preonic --json password generate --length 20
preonic --json system info
preonic --json hash text --algorithm sha256 "my secret"
```

---

## Shell Completion

Generate shell completions for Bash, Zsh, or Fish:

```bash
# Bash
preonic completion bash >> ~/.bashrc

# Zsh
preonic completion zsh >> ~/.zshrc

# Fish
preonic completion fish > ~/.config/fish/completions/preonic.fish
```

Restart your shell or source the appropriate file to enable tab completion.

---

## Architecture

```
preonic/
├── cli.py               # Typer app, root callback, global flags
├── main.py              # Entry point
├── config.py            # Multi-source config (YAML, env, CLI)
├── log.py               # Rich-integrated logging
├── constants.py         # Application constants
├── exceptions.py        # Exception hierarchy + error handler
├── commands/            # CLI command groups (one module per group)
│   ├── password_cmd.py
│   ├── json_cmd.py
│   ├── text_cmd.py
│   ├── image_cmd.py
│   ├── markdown_cmd.py
│   ├── network_cmd.py
│   ├── security_cmd.py
│   ├── system_cmd.py
│   ├── benchmark_cmd.py
│   └── ...
├── core/                # Business logic
├── models/              # Pydantic data models
├── formatters/          # Rich output formatting
├── services/            # Service layer
└── utils/               # Shared utilities
    ├── paths.py         # Cross-platform path resolution
    └── system.py        # Platform detection
```

**Key design decisions:**

- **CommandRegistry** — every toolkit registers as a Typer sub-application with
  two lines of boilerplate, making it trivial to add new command groups.
- **Service layer** — business logic lives in `services/`, decoupled from CLI
  I/O for testability.
- **Pydantic models** — all structured data uses validated Pydantic models.
- **Rich throughout** — tables, panels, progress bars, and syntax highlighting
  are consistent everywhere.
- **Lazy imports** — optional dependencies (Pillow, markdown, psutil) are
  imported only when needed, keeping startup fast.

---

## Documentation

Full documentation lives in the [`docs/`](docs/) directory:

| Document | Description |
|----------|-------------|
| [Installation](docs/installation.md) | Detailed install instructions and platform notes |
| [Configuration](docs/configuration.md) | Config file format, environment variables, precedence |
| [Commands](docs/commands.md) | Complete command reference |
| [Developer Guide](docs/developer-guide.md) | Extending preonic-cli with new commands |
| [Architecture](docs/architecture.md) | System design and data flow |
| [Plugins](docs/plugins.md) | Creating and distributing plugins |
| [Examples](docs/examples.md) | Real-world usage examples |
| [Security](docs/security.md) | Security features and best practices |
| [FAQ](docs/faq.md) | Frequently asked questions |
| [Troubleshooting](docs/troubleshooting.md) | Common issues and solutions |

---

## Contributing

Contributions are welcome. Please see [CONTRIBUTING.md](CONTRIBUTING.md) for:

- Development environment setup
- Coding standards and linting rules
- Testing requirements
- Pull request process

```bash
git clone https://github.com/Primeeex/preonic-cli.git
cd preonic-cli
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
ruff check preonic tests
mypy preonic
pytest
```

---

## Security

To report vulnerabilities, please see [SECURITY.md](SECURITY.md).

---

## License

MIT — see [LICENSE](LICENSE) for details.
