# Troubleshooting

Common issues and their solutions.

## Installation Issues

### `pip install preonic` fails

**Cause**: Outdated pip or Python version mismatch.

```bash
pip install --upgrade pip
python --version  # Must be 3.12+
```

### `ModuleNotFoundError: No module named 'preonic'`

**Cause**: preonic-cli is not installed in the active Python environment.

```bash
# Verify you're using the right Python
which python
pip show preonic

# Reinstall
pip install -e .
```

### Optional dependency import errors

**Cause**: Optional packages not installed.

```bash
# Install the specific extra
pip install "preonic[image]"      # For image commands
pip install "preonic[markdown]"   # For markdown commands
pip install "preonic[system]"     # For system commands
pip install "preonic[network]"    # For network commands
pip install "preonic[security]"   # For security commands
pip install "preonic[all]"        # For everything
```

## Command Issues

### `command not found: preonic`

**Cause**: preonic-cli is not on your PATH.

```bash
# Check if it's installed
pip show preonic

# Ensure pip's bin directory is on PATH
pip show -f preonic | head -5

# Or use python -m
python -m preonic --version
```

### `No input. Pipe text or use --file`

**Cause**: The command expects input from stdin or a file.

```bash
# Pipe input
echo "hello world" | preonic text upper

# Or use --file
preonic text upper --file input.txt
```

### `Permission denied` when running commands

**Cause**: Insufficient permissions for the operation.

```bash
# Check file permissions
preonic security permissions <file>

# Use sudo if needed (for system commands)
sudo preonic system processes
```

## Configuration Issues

### Config file not found

**Cause**: First run — the config file is created on demand.

```bash
# Create default config
preonic config show

# Or manually
preonic config reset
```

### `Invalid YAML in config file`

**Cause**: Malformed YAML syntax.

```bash
# Validate config
preonic config show

# Reset to defaults
preonic config reset
```

### Environment variable overrides not working

**Cause**: Incorrect variable naming. Use double underscores for nesting:

```bash
# Correct
export PREONIC_LOGGING__LEVEL=DEBUG

# Incorrect (single underscore)
export PREONIC_LOGGING_LEVEL=DEBUG
```

## Image Commands

### `PIL not installed` or `ModuleNotFoundError: No module named 'PIL'`

**Cause**: Pillow not installed.

```bash
pip install "preonic[image]"
```

### Image compression produces larger file

**Cause**: Quality setting too high or image already compressed.

```bash
# Try lower quality
preonic image compress photo.jpg --quality 60

# Check original info
preonic image info photo.jpg
```

## Markdown Commands

### `ModuleNotFoundError: No module named 'markdown'`

**Cause**: Markdown extras not installed.

```bash
pip install "preonic[markdown]"
```

### PDF conversion fails

**Cause**: fpdf2 not installed.

```bash
pip install "preonic[pdf]"
```

## System Commands

### `psutil not available`

**Cause**: psutil not installed.

```bash
pip install "preonic[system]"
```

### `monitor` command shows stale data

**Cause**: The monitor refreshes every 2 seconds. Press Ctrl+C to stop.

## Network Commands

### `dnspython not installed`

**Cause**: DNS extras not installed.

```bash
pip install "preonic[network]"
```

### Ping fails with "Network is unreachable"

**Cause**: No network connectivity or firewall blocking ICMP.

```bash
# Check connectivity
preonic network ip

# Try a different host
preonic network ping 1.1.1.1
```

### Port scan shows no open ports

**Cause**: Default range is 1-1024. Try a specific port:

```bash
preonic network ports localhost --port 80
preonic network ports localhost --port 1-65535
```

## Security Commands

### `cryptography not installed`

**Cause**: Security extras not installed.

```bash
pip install "preonic[security]"
```

### Encryption/decryption fails

**Cause**: Key mismatch or corrupted data.

```bash
# Generate a new key
preonic security encrypt --generate-key

# Use the exact same key for decryption
preonic security decrypt "encrypted-data" --key "same-key"
```

## Performance Issues

### Commands are slow to start

**Cause**: Cold import of heavy dependencies.

preonic-cli uses lazy imports to minimize startup time. If startup is still slow:

```bash
# Check what's slow
preonic -V --version
```

### `system monitor` uses too much CPU

The monitor refreshes every 2 seconds. This is normal. Press Ctrl+C to stop.

## Logging

### Enable debug logging

```bash
preonic -V <command>
# or
export PREONIC_LOGGING__LEVEL=DEBUG
preonic <command>
```

### Log file location

| Platform | Path |
|----------|------|
| Linux | `~/.local/state/preonic/preonic.log` |
| macOS | `~/Library/Logs/preonic/preonic.log` |
| Windows | `%LOCALAPPDATA%\preonic\preonic.log` |

```bash
# View recent logs
tail -50 ~/.local/state/preonic/preonic.log
```

## Getting More Help

```bash
preonic doctor          # Run system diagnostics
preonic help            # List all commands
preonic help <command>  # Detailed help for a command
```

If none of the above resolve your issue, please report it at:
https://github.com/Primeeex/preonic-cli/issues
