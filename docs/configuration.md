# Configuration

preonic-cli uses a multi-source configuration system with clear precedence rules.

## Precedence Order

Settings are resolved in this order (highest wins):

1. **CLI flags** — `--verbose`, `--json`, etc.
2. **Environment variables** — `PREONIC_*`
3. **Configuration file** — `config.yaml`
4. **Built-in defaults**

## Configuration File Location

| Platform | Path |
|----------|------|
| Linux | `~/.config/preonic/config.yaml` |
| macOS | `~/Library/Application Support/preonic/config.yaml` |
| Windows | `%APPDATA%\preonic\config.yaml` |

On Linux, the path respects `XDG_CONFIG_HOME` if set.

## Configuration File Format

The configuration file uses YAML format:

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

### Configuration Options

| Section | Key | Type | Default | Description |
|---------|-----|------|---------|-------------|
| `logging` | `level` | string | `WARNING` | Log level: DEBUG, INFO, WARNING, ERROR, CRITICAL |
| `logging` | `max_size_mb` | int | `10` | Maximum log file size in MB |
| `output` | `color` | bool | `true` | Enable colored output |
| `output` | `json` | bool | `false` | Default to JSON output mode |
| `update` | `check` | bool | `true` | Check for updates on startup |

## Environment Variables

All environment variables are prefixed with `PREONIC_`. Nested keys use double
underscores as separators:

```bash
# Set logging level
export PREONIC_LOGGING__LEVEL=DEBUG

# Enable JSON output by default
export PREONIC_OUTPUT__JSON=true

# Disable color output
export PREONIC_OUTPUT__COLOR=false
```

### Mapping Examples

| Environment Variable | Config Key |
|---------------------|------------|
| `PREONIC_LOGGING__LEVEL` | `logging.level` |
| `PREONIC_LOGGING__MAX_SIZE_MB` | `logging.max_size_mb` |
| `PREONIC_OUTPUT__COLOR` | `output.color` |
| `PREONIC_OUTPUT__JSON` | `output.json` |
| `PREONIC_UPDATE__CHECK` | `update.check` |

## Managing Configuration

```bash
# Show current configuration
preonic config show

# Set a configuration value
preonic config set logging.level DEBUG

# Reset to defaults
preonic config reset

# Open config file in editor
preonic config edit
```

## Output Modes

### Rich Terminal Output (default)

Commands produce formatted output with colors, tables, and progress indicators:

```bash
preonic password strength "MyPassword123!"
```

### JSON Output

Every command supports `--json` (`-j`) for machine-readable output:

```bash
preonic --json password strength "MyPassword123!"
preonic -j system info
```

JSON output is valid JSON suitable for piping to `jq` or other tools:

```bash
preonic -j password generate --length 20 | jq '.passwords[0]'
preonic -j system info | jq '.os.system'
```

### Quiet Mode

Suppress non-essential output with `--quiet` (`-q`):

```bash
preonic -q password generate --length 24
```

### Verbose Mode

Enable debug output with `--verbose` (`-V`):

```bash
preonic -V system info
```

## Data Directories

preonic-cli stores data in platform-appropriate locations:

| Purpose | Linux | macOS | Windows |
|---------|-------|-------|---------|
| Config | `~/.config/preonic/` | `~/Library/Application Support/preonic/` | `%APPDATA%\preonic\` |
| Data | `~/.local/share/preonic/` | `~/Library/Application Support/preonic/` | `%LOCALAPPDATA%\preonic\` |
| Cache | `~/.cache/preonic/` | `~/Library/Caches/preonic/` | `%LOCALAPPDATA%\preonic\` |
| Logs | `~/.local/state/preonic/` | `~/Library/Logs/preonic/` | `%LOCALAPPDATA%\preonic\` |

On Linux, these respect `XDG_CONFIG_HOME`, `XDG_DATA_HOME`, `XDG_CACHE_HOME`,
and `XDG_STATE_HOME` if set.
