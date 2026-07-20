# Commands Reference

Complete reference for every preonic-cli command.

## Global Flags

These flags work with all commands:

| Flag | Short | Description |
|------|-------|-------------|
| `--version` | `-v` | Show version and exit |
| `--verbose` | `-V` | Enable verbose (debug) output |
| `--quiet` | `-q` | Suppress non-essential output |
| `--json` | `-j` | Output results as JSON |
| `--help` | | Show help and exit |

---

## Password Commands

Generate, analyze, and validate passwords.

### `password generate`

Generate secure random passwords.

```bash
preonic password generate [OPTIONS]
```

| Option | Short | Default | Description |
|--------|-------|---------|-------------|
| `--length` | `-l` | `20` | Length of each password |
| `--count` | `-n` | `1` | Number of passwords to generate |
| `--no-numbers` | | `false` | Exclude numbers |
| `--no-symbols` | | `false` | Exclude symbols |
| `--no-uppercase` | | `false` | Exclude uppercase letters |
| `--no-lowercase` | | `false` | Exclude lowercase letters |
| `--ambiguous` | | `false` | Include ambiguous characters (O0Il1) |
| `--pronounceable` | | `false` | Generate pronounceable passwords |
| `--diceware` | | `false` | Generate Diceware passphrases |
| `--words` | | `6` | Number of Diceware words |
| `--copy` | `-c` | `false` | Copy first password to clipboard |

```bash
preonic password generate --length 24
preonic password generate --count 5 --no-symbols
preonic password generate --diceware --words 6
preonic password generate --pronounceable --length 16
```

### `password strength`

Analyze password strength with a score (0–100), label, and feedback.

```bash
preonic password strength <PASSWORD>
```

```bash
preonic password strength "MyP@ssw0rd!"
```

### `password entropy`

Calculate Shannon entropy in bits.

```bash
preonic password entropy <PASSWORD>
```

```bash
preonic password entropy "correcthorsebatterystaple"
```

### `password check`

Validate a password against common rules and patterns.

```bash
preonic password check <PASSWORD>
```

```bash
preonic password check "abc123"
```

---

## JSON Commands

Manipulate JSON data from files or stdin.

### `json format`

Pretty-print JSON with configurable indentation.

```bash
preonic json format [OPTIONS]
```

| Option | Short | Default | Description |
|--------|-------|---------|-------------|
| `--file` | `-f` | | JSON file to read |
| `--indent` | | `2` | Indentation spaces |
| `--sort` | `-s` | `false` | Sort object keys |

```bash
echo '{"name":"test","value":42}' | preonic json format
preonic json format --file data.json --indent 4 --sort
```

### `json validate`

Validate JSON and report errors.

```bash
preonic json validate [OPTIONS]
```

| Option | Short | Description |
|--------|-------|-------------|
| `--file` | `-f` | JSON file to read |

```bash
echo '{"name": "test"}' | preonic json validate
preonic json validate --file data.json
```

### `json minify`

Compact JSON by removing whitespace.

```bash
preonic json minify [OPTIONS]
```

| Option | Short | Description |
|--------|-------|-------------|
| `--file` | `-f` | JSON file to read |

```bash
echo '{"name": "test"}' | preonic json minify
```

### `json sort`

Sort JSON object keys alphabetically.

```bash
preonic json sort [OPTIONS]
```

| Option | Short | Default | Description |
|--------|-------|---------|-------------|
| `--file` | `-f` | | JSON file to read |
| `--reverse` | `-r` | `false` | Reverse sort order |

```bash
preonic json sort --file config.json --reverse
```

### `json diff`

Show differences between two JSON files.

```bash
preonic json diff <FILE_A> <FILE_B>
```

```bash
preonic json diff old.json new.json
```

### `json query`

Query a JSON value by dot-notation key path.

```bash
preonic json query <KEY> [OPTIONS]
```

| Option | Short | Description |
|--------|-------|-------------|
| `--file` | `-f` | JSON file to read |

```bash
echo '{"server":{"port":8080}}' | preonic json query "server.port"
preonic json query "database.host" --file config.json
```

---

## Text Commands

Analyze and transform text from files or stdin.

### `text count`

Count characters, words, lines, and bytes.

```bash
preonic text count [OPTIONS]
```

| Option | Short | Description |
|--------|-------|-------------|
| `--file` | `-f` | File to read |

```bash
echo "Hello World" | preonic text count
preonic text count --file document.txt
```

### `text sort`

Sort lines of text.

```bash
preonic text sort [OPTIONS]
```

| Option | Short | Default | Description |
|--------|-------|---------|-------------|
| `--file` | `-f` | | File to read |
| `--reverse` | `-r` | `false` | Reverse sort |
| `--unique` | `-u` | `false` | Remove duplicates |
| `--ignore-case` | `-i` | `false` | Case-insensitive sort |

```bash
echo -e "c\nb\na" | preonic text sort
echo -e "Banana\napple\nCherry" | preonic text sort --ignore-case
```

### `text unique`

Remove duplicate lines, preserving order.

```bash
preonic text unique [OPTIONS]
```

| Option | Short | Description |
|--------|-------|-------------|
| `--file` | `-f` | File to read |
| `--ignore-case` | `-i` | Case-insensitive comparison |

```bash
echo -e "a\nb\na\nc" | preonic text unique
```

### `text clean`

Normalize whitespace (collapse spaces, strip, remove blank lines).

```bash
preonic text clean [OPTIONS]
```

| Option | Short | Description |
|--------|-------|-------------|
| `--file` | `-f` | File to read |

```bash
echo "  Hello   World  " | preonic text clean
```

### `text lower`

Convert text to lowercase.

```bash
preonic text lower [OPTIONS]
```

| Option | Short | Description |
|--------|-------|-------------|
| `--file` | `-f` | File to read |

```bash
echo "HELLO WORLD" | preonic text lower
```

### `text upper`

Convert text to uppercase.

```bash
preonic text upper [OPTIONS]
```

| Option | Short | Description |
|--------|-------|-------------|
| `--file` | `-f` | File to read |

```bash
echo "hello world" | preonic text upper
```

### `text title`

Convert text to Title Case.

```bash
preonic text title [OPTIONS]
```

| Option | Short | Description |
|--------|-------|-------------|
| `--file` | `-f` | File to read |

```bash
echo "hello world" | preonic text title
```

### `text camel`

Convert text to camelCase.

```bash
preonic text camel [TEXT]
```

```bash
preonic text camel "hello world"
echo "hello world" | preonic text camel
```

### `text snake`

Convert text to snake_case.

```bash
preonic text snake [TEXT]
```

```bash
preonic text snake "hello world"
```

### `text kebab`

Convert text to kebab-case.

```bash
preonic text kebab [TEXT]
```

```bash
preonic text kebab "hello world"
```

### `text reverse`

Reverse the text.

```bash
preonic text reverse [OPTIONS]
```

| Option | Short | Description |
|--------|-------|-------------|
| `--file` | `-f` | File to read |

```bash
echo "hello" | preonic text reverse
```

### `text trim`

Strip leading and trailing whitespace.

```bash
preonic text trim [OPTIONS]
```

| Option | Short | Description |
|--------|-------|-------------|
| `--file` | `-f` | File to read |

```bash
echo "  hello  " | preonic text trim
```

### `text dedupe`

Remove consecutive duplicate lines.

```bash
preonic text dedupe [OPTIONS]
```

| Option | Short | Description |
|--------|-------|-------------|
| `--file` | `-f` | File to read |

```bash
echo -e "a\na\nb\nc\nc" | preonic text dedupe
```

---

## Developer Commands

Developer utilities for everyday tasks.

### `dev uuid`

Generate UUIDs (v1 or v4).

```bash
preonic dev uuid [OPTIONS]
```

| Option | Short | Default | Description |
|--------|-------|---------|-------------|
| `--version` | `-v` | `4` | UUID version: 1 or 4 |
| `--count` | `-n` | `1` | Number of UUIDs to generate |

```bash
preonic dev uuid
preonic dev uuid --version 1 --count 5
```

### `dev hash`

Hash data or files using any hashlib algorithm.

```bash
preonic dev hash [DATA] [OPTIONS]
```

| Option | Short | Default | Description |
|--------|-------|---------|-------------|
| `--algorithm` | `-a` | `sha256` | Hash algorithm |
| `--file` | `-f` | | File to hash |
| `--list` | `-l` | `false` | List available algorithms |

```bash
preonic dev hash "hello world"
preonic dev hash --file document.txt --algorithm sha512
preonic dev hash --list
```

### `dev base64`

Base64 encode or decode.

```bash
preonic dev base64 [DATA] [OPTIONS]
```

| Option | Short | Description |
|--------|-------|-------------|
| `--decode` | `-d` | Decode instead of encode |
| `--file` | `-f` | File to encode |

```bash
preonic dev base64 "Hello World"
preonic dev base64 "SGVsbG8gV29ybGQ=" --decode
```

### `dev timestamp`

Convert between Unix timestamps and ISO 8601 dates.

```bash
preonic dev timestamp <VALUE>
```

```bash
preonic dev timestamp 1700000000
preonic dev timestamp "2024-01-15T12:00:00Z"
```

### `dev regex`

Test regex patterns against strings.

```bash
preonic dev regex <PATTERN> [OPTIONS]
```

| Option | Short | Description |
|--------|-------|-------------|
| `--test` | `-t` | Test string to match against |

```bash
preonic dev regex '\d+' --test "abc123def456"
echo "test123" | preonic dev regex '\d+'
```

### `dev gitignore`

Generate `.gitignore` files from templates.

```bash
preonic dev gitignore <TEMPLATE> [OPTIONS]
```

| Option | Short | Description |
|--------|-------|-------------|
| `--output` | `-o` | Output file path |

Available templates: `python`, `node`, `go`, `rust`, `java`

```bash
preonic dev gitignore python
preonic dev gitignore node --output .gitignore
```

### `dev env`

Display environment variables.

```bash
preonic dev env [NAME] [OPTIONS]
```

| Option | Short | Description |
|--------|-------|-------------|
| `--sort` | `-s` | Sort variables alphabetically |

```bash
preonic dev env
preonic dev env PATH
preonic dev env --sort
```

---

## Image Commands

Compress, convert, resize, and inspect images. Requires `pip install "preonic[image]"`.

### `image info`

Show image file format, dimensions, mode, size, and EXIF data.

```bash
preonic image info <FILE>
```

```bash
preonic image info photo.jpg
```

### `image compress`

Reduce image file size using quality and optional max dimensions.

```bash
preonic image compress <FILE> [OPTIONS]
```

| Option | Short | Default | Description |
|--------|-------|---------|-------------|
| `--output` | `-o` | | Output file path |
| `--quality` | `-q` | `85` | JPEG/WebP quality (1-100) |
| `--max-width` | `-w` | | Maximum width in pixels |
| `--max-height` | `-h` | | Maximum height in pixels |
| `--overwrite` | | `false` | Overwrite existing output |

```bash
preonic image compress photo.jpg --quality 80
preonic image compress photo.jpg compressed.jpg --max-width 1920
```

### `image convert`

Convert between JPG, PNG, and WebP formats.

```bash
preonic image convert <FILE> <OUTPUT> [OPTIONS]
```

| Option | Short | Default | Description |
|--------|-------|---------|-------------|
| `--quality` | `-q` | `90` | Output quality (1-100) |
| `--overwrite` | | `false` | Overwrite existing output |

```bash
preonic image convert photo.jpg photo.webp
preonic image convert image.png image.jpg --quality 95
```

### `image resize`

Resize images by width, height, percentage, or max dimensions. Preserves aspect ratio.

```bash
preonic image resize <FILE> <OUTPUT> [OPTIONS]
```

| Option | Short | Description |
|--------|-------|-------------|
| `--width` | `-w` | Target width in pixels |
| `--height` | `-h` | Target height in pixels |
| `--percentage` | `-p` | Resize by percentage |
| `--max-width` | | Maximum width (preserves aspect ratio) |
| `--max-height` | | Maximum height (preserves aspect ratio) |
| `--overwrite` | | Overwrite existing output |

```bash
preonic image resize photo.jpg thumb.png --width 300
preonic image resize photo.jpg half.png --percentage 50
preonic image resize photo.jpg fitted.jpg --max-width 1920 --max-height 1080
```

### `image metadata`

Extract all metadata including EXIF tags.

```bash
preonic image metadata <FILE>
```

```bash
preonic image metadata photo.jpg
```

### `image batch`

Process multiple images or directories with shared options.

```bash
preonic image batch <FILES|DIRS>... [OPTIONS]
```

| Option | Short | Default | Description |
|--------|-------|---------|-------------|
| `--output-dir` | `-o` | | Output directory |
| `--quality` | `-q` | `85` | Output quality (1-100) |
| `--max-width` | `-w` | | Maximum width in pixels |
| `--max-height` | `-h` | | Maximum height in pixels |
| `--convert` | `-c` | | Convert to format: jpg, png, webp |
| `--overwrite` | | `false` | Overwrite existing output |
| `--preserve-metadata` | | `false` | Preserve EXIF metadata |
| `--recursive` | `-r` | `false` | Process directories recursively |

```bash
preonic image batch ./images --convert webp --output-dir ./webp --recursive
preonic image batch *.png --quality 80 --overwrite
```

---

## Markdown Commands

Convert, preview, and analyze Markdown files. Requires `pip install "preonic[markdown]"`.

### `markdown convert`

Convert Markdown to HTML, plain text, DOCX, or PDF.

```bash
preonic markdown convert [OPTIONS]
```

| Option | Short | Default | Description |
|--------|-------|---------|-------------|
| `--file` | `-f` | | Markdown file to read |
| `--output` | `-o` | | Output file path |
| `--format` | `-t` | `html` | Output format: html, text, docx, pdf |

```bash
preonic markdown convert --file doc.md --format html
preonic markdown convert --file doc.md --format pdf --output doc.pdf
echo "# Hello" | preonic markdown convert --format text
```

### `markdown preview`

Preview Markdown content with Rich terminal rendering.

```bash
preonic markdown preview [OPTIONS]
```

| Option | Short | Default | Description |
|--------|-------|---------|-------------|
| `--file` | `-f` | | Markdown file to read |
| `--lines` | `-n` | `10` | Number of lines to preview |
| `--raw` | | `false` | Show raw text instead of rendered preview |

```bash
preonic markdown preview --file README.md --lines 30
preonic markdown preview --file doc.md --raw
```

### `markdown extract`

Extract front matter and metadata from a Markdown file.

```bash
preonic markdown extract <FILE>
```

```bash
preonic markdown extract doc.md
```

### `markdown info`

Display word count, heading count, links, code blocks, reading time, and more.

```bash
preonic markdown info <FILE>
```

```bash
preonic markdown info README.md
```

---

## System Commands

System information, monitoring, and hardware detection. Requires `pip install "preonic[system]"`.

### `system info`

Display comprehensive system information.

```bash
preonic system info [OPTIONS]
```

| Option | Short | Description |
|--------|-------|-------------|
| `--verbose` | `-v` | Show detailed information |

```bash
preonic system info
preonic system info --verbose
```

### `system resources`

Show current CPU, memory, disk, and network usage.

```bash
preonic system resources
```

### `system monitor`

Display live system monitoring (CPU, RAM, disk, network). Press Ctrl+C to stop.

```bash
preonic system monitor
```

### `system hardware`

Detect and display hardware information (CPU, RAM, GPU, storage).

```bash
preonic system hardware
```

### `system processes`

List running processes with CPU, memory, and runtime details.

```bash
preonic system processes [OPTIONS]
```

| Option | Short | Default | Description |
|--------|-------|---------|-------------|
| `--search` | `-s` | | Filter by process name |
| `--sort` | | `cpu` | Sort field: cpu, memory, pid, name, runtime |
| `--reverse` | `-r` | `false` | Reverse sort order |
| `--limit` | `-n` | | Maximum number of processes to show |

```bash
preonic system processes --sort memory --limit 20
preonic system processes --search python
```

### `system environment`

Display environment variables.

```bash
preonic system environment
```

---

## Network Commands

Network diagnostics: ping, DNS, IP, ports, interfaces. Requires `pip install "preonic[network]"`.

### `network ping`

Ping a host and show latency statistics.

```bash
preonic network ping <HOST> [OPTIONS]
```

| Option | Short | Default | Description |
|--------|-------|---------|-------------|
| `--count` | `-c` | `4` | Number of packets |
| `--timeout` | `-t` | `5` | Timeout per packet (seconds) |

```bash
preonic network ping google.com
preonic network ping 8.8.8.8 --count 10
```

### `network dns`

Perform DNS lookups.

```bash
preonic network dns <HOSTNAME> [OPTIONS]
```

| Option | Short | Default | Description |
|--------|-------|---------|-------------|
| `--type` | `-t` | `A` | Record type: A, AAAA, CNAME, MX, TXT, NS, SOA, PTR |

```bash
preonic network dns google.com
preonic network dns google.com --type MX
preonic network dns 8.8.8.8 --type PTR
```

### `network ip`

Show local and public IP addresses, gateway, and DNS servers.

```bash
preonic network ip
```

### `network ports`

Scan TCP ports on a host.

```bash
preonic network ports <HOST> [OPTIONS]
```

| Option | Short | Default | Description |
|--------|-------|---------|-------------|
| `--port` | `-p` | `1-1024` | Single port or range (e.g. 80 or 1-1024) |
| `--timeout` | `-t` | `2.0` | Connection timeout (seconds) |

```bash
preonic network ports localhost
preonic network ports 192.168.1.1 --port 80
preonic network ports example.com --port 1-1024
```

### `network interfaces`

Display network interface information.

```bash
preonic network interfaces
```

---

## Security Commands

Security tools: entropy, hashing, tokens, encryption, audit. Requires `pip install "preonic[security]"`.

### `security entropy`

Calculate password entropy and strength rating.

```bash
preonic security entropy <PASSWORD>
```

```bash
preonic security entropy "MyP@ssw0rd!"
```

### `security hash`

Hash data or files using various algorithms. Supports verification.

```bash
preonic security hash [DATA] [OPTIONS]
```

| Option | Short | Default | Description |
|--------|-------|---------|-------------|
| `--algorithm` | `-a` | `sha256` | Hash algorithm |
| `--file` | `-f` | | Hash a file instead of text |
| `--verify` | | | Verify hash against expected value |

```bash
preonic security hash "hello world"
preonic security hash --file document.txt --algorithm sha512
preonic security hash "data" --verify "expected_hash_value"
```

### `security token`

Generate secure random tokens.

```bash
preonic security token [OPTIONS]
```

| Option | Short | Default | Description |
|--------|-------|---------|-------------|
| `--length` | `-l` | `32` | Token length |
| `--type` | `-t` | `hex` | Token type: hex, urlsafe, random |
| `--count` | `-n` | `1` | Number of tokens to generate |

```bash
preonic security token
preonic security token --length 64 --type urlsafe
preonic security token --count 5 --type hex
```

### `security encrypt`

Encrypt text or files using Fernet authenticated encryption.

```bash
preonic security encrypt [DATA] [OPTIONS]
```

| Option | Short | Description |
|--------|-------|-------------|
| `--key` | `-k` | Encryption key |
| `--file` | `-f` | Encrypt a file instead of text |
| `--generate-key` | | Generate a new encryption key |

```bash
preonic security encrypt --generate-key
preonic security encrypt "secret data" --key "your-key-here"
preonic security encrypt --file document.txt --key "your-key-here"
```

### `security decrypt`

Decrypt text or files using Fernet authenticated encryption.

```bash
preonic security decrypt [DATA] [OPTIONS]
```

| Option | Short | Description |
|--------|-------|-------------|
| `--key` | `-k` | Decryption key (prompted if not provided) |
| `--file` | `-f` | Decrypt a file instead of text |

```bash
preonic security decrypt "encrypted-data" --key "your-key-here"
preonic security decrypt --file document.enc --key "your-key-here"
```

### `security audit`

Audit files for dangerous permissions and security risks.

```bash
preonic security audit [PATH] [OPTIONS]
```

| Option | Short | Description |
|--------|-------|-------------|
| `--recursive` | `-r` | Scan directories recursively |
| `--secrets` | | Check for exposed secrets |

```bash
preonic security audit
preonic security audit /path/to/project --recursive --secrets
```

### `security permissions`

Show file or directory permissions with risk assessment.

```bash
preonic security permissions <PATH>
```

```bash
preonic security permissions /etc/passwd
```

---

## Plugin Commands

Discover, install, and manage CLI plugins.

### `plugins list`

Show all installed plugins.

```bash
preonic plugins list
```

### `plugins info`

Show detailed information about a plugin.

```bash
preonic plugins info <NAME>
```

### `plugins install`

Install a plugin from source code or file path.

```bash
preonic plugins install <NAME> --source <CODE_OR_PATH>
```

```bash
preonic plugins install hello --source "print('hello')"
preonic plugins install myplugin --source ./my_plugin.py
```

### `plugins remove`

Remove an installed plugin.

```bash
preonic plugins remove <NAME>
```

---

## Help Command

Searchable, detailed command information.

### `help` (no argument)

List all available commands with descriptions.

```bash
preonic help
```

### `help <command>`

Show detailed help panel for a specific command.

```bash
preonic help json
preonic help password
```

---

## System Commands (Built-in)

### `doctor`

Run comprehensive system health checks.

```bash
preonic doctor [OPTIONS]
```

| Option | Short | Description |
|--------|-------|-------------|
| `--verbose` | `-V` | Show extra detail |

```bash
preonic doctor
preonic doctor --verbose
```

### `version`

Show version and environment information.

```bash
preonic version
```

### `config`

Manage configuration.

```bash
preonic config show
preonic config set <KEY> <VALUE>
preonic config reset
preonic config edit
```

### `completion`

Generate shell completion scripts.

```bash
preonic completion <SHELL>
```

Supported shells: `bash`, `zsh`, `fish`, `powershell`

### `update`

Check for available updates.

```bash
preonic update
```

### `cache`

Manage the preonic cache directory.

```bash
preonic cache
```

### `banner`

Display the application banner.

```bash
preonic banner
```

### `about`

Show project information and credits.

```bash
preonic about
```

### `info`

Display system and application information.

```bash
preonic info
```

### `diagnostics`

Run the diagnostic framework.

```bash
preonic diagnostics
```
