# Installation

## Requirements

- Python 3.12 or later
- pip (included with Python)

## Install from PyPI

```bash
pip install preonic
```

## Install with Optional Dependencies

```bash
# Image processing support
pip install "preonic[image]"

# Markdown processing support
pip install "preonic[markdown]"

# PDF export support
pip install "preonic[pdf]"

# System monitoring support
pip install "preonic[system]"

# Network diagnostics support
pip install "preonic[network]"

# Security tools support
pip install "preonic[security]"

# Everything
pip install "preonic[all]"
```

## Install from Source

```bash
git clone https://github.com/Primeeex/preonic-cli.git
cd preonic-cli
pip install -e ".[all]"
```

## Development Install

```bash
git clone https://github.com/Primeeex/preonic-cli.git
cd preonic-cli
python -m venv .venv
source .venv/bin/activate  # Linux/macOS
# .venv\Scripts\activate   # Windows
pip install -e ".[dev,image,markdown,pdf,system,network,security]"
```

## Shell Completion

preonic-cli can generate shell completion scripts for Bash, Zsh, Fish, and PowerShell.

```bash
# Bash
preonic completion bash >> ~/.bashrc

# Zsh
preonic completion zsh >> ~/.zshrc

# Fish
preonic completion fish > ~/.config/fish/completions/preonic.fish

# PowerShell
preonic completion powershell >> $PROFILE
```

After adding the completion script, restart your shell or source the config file.

## Verify Installation

```bash
preonic --version
preonic doctor
```

The `doctor` command runs system health checks to confirm everything is working correctly.

## Optional Dependencies Reference

| Extra | Package | Version | Purpose |
|-------|---------|---------|---------|
| `image` | Pillow | >= 10.0.0 | Image compression, conversion, resize |
| `markdown` | markdown | >= 3.5.0 | Markdown to HTML/text conversion |
| `markdown` | python-docx | >= 1.1.0 | Markdown to DOCX conversion |
| `pdf` | fpdf2 | >= 2.7.0 | Markdown to PDF conversion |
| `system` | psutil | >= 5.9.0 | CPU, memory, disk, process monitoring |
| `network` | dnspython | >= 2.4.0 | DNS lookups and network diagnostics |
| `security` | cryptography | >= 41.0.0 | Encryption, hashing, token generation |
| `dev` | pytest | >= 8.0.0 | Testing framework |
| `dev` | pytest-cov | >= 5.0.0 | Test coverage reporting |
| `dev` | ruff | >= 0.5.0 | Linting and formatting |
| `dev` | mypy | >= 1.10.0 | Static type checking |

## Uninstalling

```bash
pip uninstall preonic
```

Cache and configuration files are stored separately and must be removed manually:

```bash
# Linux
rm -rf ~/.config/preonic
rm -rf ~/.cache/preonic
rm -rf ~/.local/share/preonic

# macOS
rm -rf ~/Library/Application\ Support/preonic
rm -rf ~/Library/Caches/preonic

# Windows
rmdir /s %APPDATA%\preonic
rmdir /s %LOCALAPPDATA%\preonic
```
