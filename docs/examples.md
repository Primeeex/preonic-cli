# Examples

Real-world usage examples, scripts, and automation patterns.

## Password Management

### Generate a Strong Password for a New Account

```bash
preonic password generate --length 24
```

### Generate Multiple Passwords

```bash
preonic password generate --count 5 --length 20
```

### Generate a Memorable Passphrase

```bash
preonic password generate --diceware --words 6
```

### Check if a Password Is Strong Enough

```bash
preonic password strength "MyP@ssw0rd!"
preonic password check "MyP@ssw0rd!"
preonic password entropy "MyP@ssw0rd!"
```

### Generate and Copy to Clipboard

```bash
preonic password generate --length 24 --copy
```

## JSON Processing

### Pretty-print a JSON File

```bash
preonic json format --file config.json
preonic json format --file config.json --indent 4
```

### Minify JSON for Production

```bash
preonic json minify --file config.json > config.min.json
```

### Sort JSON Keys

```bash
preonic json sort --file config.json
preonic json sort --file config.json --reverse
```

### Validate JSON Before Deploying

```bash
cat data.json | preonic json validate
preonic json validate --file api-response.json
```

### Compare Two JSON Configs

```bash
preonic json diff old-config.json new-config.json
```

### Extract a Value from JSON

```bash
preonic json query "database.host" --file config.json
preonic json query "server.port" --file config.json
```

### Pipeline: Format and Minify

```bash
cat data.json | preonic json format --sort | preonic json minify
```

## Text Processing

### Count Words in a File

```bash
preonic text count --file document.txt
echo "Hello World" | preonic text count
```

### Sort a List of Names

```bash
preonic text sort --file names.txt
echo -e "Charlie\nAlice\nBob" | preonic text sort
```

### Remove Duplicates from a List

```bash
preonic text unique --file cities.txt
echo -e "NYC\nLA\nNYC\nSF" | preonic text unique
```

### Convert Variable Names Between Cases

```bash
preonic text camel "hello world"       # helloWorld
preonic text snake "hello world"       # hello_world
preonic text kebab "hello world"       # hello-world
```

### Clean Up Whitespace

```bash
preonic text clean --file messy.txt
echo "  Hello   World  " | preonic text clean
```

### Deduplicate Log Lines

```bash
preonic text dedupe --file app.log
```

### Pipeline: Clean and Sort

```bash
cat data.txt | preonic text clean | preonic text sort | preonic text unique
```

## Developer Utilities

### Generate UUIDs

```bash
preonic dev uuid                          # Single UUID v4
preonic dev uuid --count 5                # Five UUIDs
preonic dev uuid --version 1              # UUID v1 (time-based)
```

### Hash Files for Integrity Checks

```bash
preonic dev hash --file document.txt
preonic dev hash --file document.txt --algorithm sha512
preonic dev hash "hello world" --algorithm md5
```

### Base64 Encode/Decode

```bash
preonic dev base64 "Hello World"
preonic dev base64 "SGVsbG8gV29ybGQ=" --decode
```

### Convert Timestamps

```bash
preonic dev timestamp 1700000000
preonic dev timestamp "2024-01-15T12:00:00Z"
```

### Test Regex Patterns

```bash
preonic dev regex '\d{3}-\d{4}' --test "Call 555-1234 now"
echo "user@example.com" | preonic dev regex '[\w.]+@[\w.]+'
```

### Generate .gitignore Files

```bash
preonic dev gitignore python
preonic dev gitignore node --output .gitignore
preonic dev gitignore rust
```

### Inspect Environment Variables

```bash
preonic dev env
preonic dev env PATH
preonic dev env --sort
```

## System Diagnostics

### Check System Health

```bash
preonic doctor
preonic doctor --verbose
```

### View System Information

```bash
preonic system info
preonic system info --verbose
```

### Monitor System Resources

```bash
preonic system resources
preonic system monitor    # Live dashboard (Ctrl+C to stop)
```

### Inspect Hardware

```bash
preonic system hardware
```

### List Processes by Memory Usage

```bash
preonic system processes --sort memory --limit 20
```

### Find a Process

```bash
preonic system processes --search python
```

## Network Diagnostics

### Ping a Host

```bash
preonic network ping google.com
preonic network ping 8.8.8.8 --count 10
```

### DNS Lookup

```bash
preonic network dns google.com
preonic network dns google.com --type MX
preonic network dns 8.8.8.8 --type PTR
```

### Check Your IP

```bash
preonic network ip
```

### Scan Ports

```bash
preonic network ports localhost
preonic network ports example.com --port 80
preonic network ports example.com --port 1-1024
```

### List Network Interfaces

```bash
preonic network interfaces
```

## Security

### Audit a Project for Security Issues

```bash
preonic security audit . --recursive --secrets
```

### Check File Permissions

```bash
preonic security permissions /etc/passwd
preonic security permissions ./secret.key
```

### Generate Encryption Keys

```bash
preonic security encrypt --generate-key
```

### Encrypt and Decrypt Data

```bash
# Generate key
KEY=$(preonic security encrypt --generate-key | grep -oP 'Key: \K.*')

# Encrypt
preonic security encrypt "sensitive data" --key "$KEY"

# Decrypt
preonic security decrypt "gAAAAA..." --key "$KEY"
```

### Generate Secure Tokens

```bash
preonic security token
preonic security token --length 64 --type urlsafe
preonic security token --count 10
```

### Hash and Verify

```bash
preonic security hash "data" --algorithm sha256
preonic security hash "data" --verify "expected_hash"
```

## Image Processing

### Get Image Information

```bash
preonic image info photo.jpg
```

### Compress Images

```bash
preonic image compress photo.jpg --quality 80
preonic image compress photo.jpg --quality 60 --max-width 1920
```

### Convert Formats

```bash
preonic image convert photo.jpg photo.webp
preonic image convert image.png image.jpg --quality 95
```

### Resize Images

```bash
preonic image resize photo.jpg thumb.png --width 300
preonic image resize photo.jpg half.png --percentage 50
preonic image resize photo.jpg fitted.jpg --max-width 1920 --max-height 1080
```

### Batch Process Images

```bash
preonic image batch ./photos --convert webp --output-dir ./webp --recursive
preonic image batch *.png --quality 80 --overwrite
```

## Markdown Processing

### Convert Markdown to HTML

```bash
preonic markdown convert --file doc.md --format html
preonic markdown convert --file doc.md --format html --output doc.html
```

### Convert Markdown to PDF

```bash
preonic markdown convert --file doc.md --format pdf --output doc.pdf
```

### Preview Markdown in Terminal

```bash
preonic markdown preview --file README.md --lines 30
preonic markdown preview --file README.md --raw
```

### Get Document Statistics

```bash
preonic markdown info README.md
preonic markdown extract doc.md
```

## Shell Automation Scripts

### Backup Script

```bash
#!/bin/bash
# backup.sh — Create a timestamped backup

TIMESTAMP=$(preonic dev timestamp "$(date +%s)" | jq -r '.iso' | tr ':' '-')
BACKUP_NAME="backup_${TIMESTAMP}.tar.gz"

tar -czf "$BACKUP_NAME" ~/Documents
echo "Backup created: $BACKUP_NAME"
```

### Project Setup Script

```bash
#!/bin/bash
# setup-project.sh — Initialize a new project

preonic dev gitignore python --output .gitignore
preonic dev uuid --count 1 > .project-id
echo "# My Project" > README.md
git init
echo "Project initialized."
```

### Log Analysis

```bash
#!/bin/bash
# analyze-logs.sh — Analyze log files

echo "=== Unique error messages ==="
grep "ERROR" app.log | preonic text unique

echo "=== Error count by type ==="
grep "ERROR" app.log | preonic text count

echo "=== Sorted error messages ==="
grep "ERROR" app.log | preonic text sort | preonic text unique
```

### Config Management

```bash
#!/bin/bash
# check-config.sh — Validate configuration files

for f in *.json; do
    echo -n "$f: "
    preonic json validate --file "$f" 2>/dev/null && echo "OK" || echo "INVALID"
done
```

### JSON Pipeline

```bash
#!/bin/bash
# process-api-response.sh — Process API responses

curl -s https://api.example.com/data | \
    preonic json format --sort | \
    preonic json query "results" | \
    preonic json minify > processed.json
```

## Combining Commands

### Generate Password and Store in Config

```bash
PASSWORD=$(preonic password generate --length 24)
echo "{\"db_password\": \"$PASSWORD\"}" | preonic json format > db-config.json
```

### Audit and Report

```bash
preonic security audit . --recursive --secrets --json > audit-report.json
preonic json format --file audit-report.json --sort
```

### Batch Image Processing with JSON Output

```bash
preonic -j image batch ./photos --convert webp --output-dir ./webp --recursive | \
    jq '[.[] | select(.error)] | length'
```

### System Health Check Script

```bash
#!/bin/bash
# health-check.sh — Quick system health check

echo "=== System Info ==="
preonic system info --json | jq '{os: .os.system, uptime: .uptime_seconds}'

echo "=== Resources ==="
preonic system resources --json | jq '{cpu: .cpu_percent, memory: .memory.percent}'

echo "=== Doctor ==="
preonic doctor
```
