# Frequently Asked Questions

## General

### What is preonic-cli?

preonic-cli is a command-line toolkit that combines password tools, text processing,
JSON manipulation, developer utilities, image processing, system diagnostics,
network tools, and security auditing into a single, unified interface.

### What Python version do I need?

Python 3.12 or later is required.

### Is preonic-cli free?

Yes. preonic-cli is released under the MIT License.

### Does preonic-cli work on Windows?

Yes. preonic-cli is cross-platform and supports Linux, macOS, and Windows.

## Installation

### How do I install preonic-cli?

```bash
pip install preonic
```

Or with all optional features:

```bash
pip install "preonic[all]"
```

### How do I install optional features?

```bash
pip install "preonic[image]"       # Image processing
pip install "preonic[markdown]"    # Markdown conversion
pip install "preonic[system]"      # System monitoring
pip install "preonic[network]"     # Network diagnostics
pip install "preonic[security]"    # Security tools
pip install "preonic[all]"         # Everything
```

### How do I update preonic-cli?

```bash
pip install --upgrade preonic
```

### How do I uninstall preonic-cli?

```bash
pip uninstall preonic
```

## Usage

### How do I get help for a command?

```bash
preonic --help                      # Global help
preonic password --help             # Command group help
preonic password generate --help    # Subcommand help
preonic help                        # Searchable command index
preonic help password               # Detailed help for a command
```

### How do I use JSON output?

Add `--json` or `-j` to any command:

```bash
preonic -j password generate --length 20
preonic --json system info
```

JSON output can be piped to `jq`:

```bash
preonic -j system info | jq '.os.system'
```

### How do I pipe input to commands?

Most commands accept input from stdin:

```bash
echo '{"name":"test"}' | preonic json format
cat file.txt | preonic text sort
cat image.png | preonic text count
```

Or use `--file` to read from a file:

```bash
preonic json format --file data.json
preonic text sort --file names.txt
```

### How do I generate shell completions?

```bash
preonic completion bash >> ~/.bashrc
preonic completion zsh >> ~/.zshrc
preonic completion fish > ~/.config/fish/completions/preonic.fish
```

## Configuration

### Where is the config file?

| Platform | Path |
|----------|------|
| Linux | `~/.config/preonic/config.yaml` |
| macOS | `~/Library/Application Support/preonic/config.yaml` |
| Windows | `%APPDATA%\preonic\config.yaml` |

### How do I set a config value?

```bash
preonic config set logging.level DEBUG
```

Or set an environment variable:

```bash
export PREONIC_LOGGING__LEVEL=DEBUG
```

### What takes precedence?

CLI flags > Environment variables > Config file > Built-in defaults.

## Troubleshooting

### A command says a module is not installed

Install the required optional dependency:

```bash
pip install "preonic[<extra>]"
```

Where `<extra>` is `image`, `markdown`, `system`, `network`, or `security`.

### Colors are not showing

Check that your terminal supports color. Set `COLORTERM=truecolor` if needed.
Disable color output with:

```bash
preonic config set output.color false
```

### The output is too verbose

Use quiet mode:

```bash
preonic -q <command>
```

### JSON output is malformed

Ensure the input is valid JSON before piping. Use `preonic json validate` to check:

```bash
cat data.json | preonic json validate
preonic json validate --file data.json
```

## Development

### How do I run tests?

```bash
pytest
pytest --cov=preonic
```

### How do I lint the code?

```bash
ruff check preonic tests
ruff format preonic tests
```

### How do I run type checking?

```bash
mypy preonic
```

### How do I add a new command?

See the [Developer Guide](developer-guide.md) for step-by-step instructions.

### How do I contribute?

See the [Contributing Guide](contributing.md).
