# Security

Security features, best practices, and guidance for preonic-cli.

## Security Features

### Password Generation

preonic-cli provides cryptographically secure password generation:

```bash
preonic password generate --length 24
```

- Uses `secrets` module (cryptographic RNG)
- Supports standard, pronounceable, and Diceware modes
- Configurable character sets and length
- Optional clipboard integration

### Password Analysis

```bash
preonic password strength "MyPassword123!"
preonic password entropy "MyPassword123!"
preonic password check "MyPassword123!"
```

- Shannon entropy calculation in bits
- Strength scoring (0-100) with labels
- Pattern detection (common passwords, sequential chars, etc.)
- Actionable feedback and recommendations

### Encryption

Fernet symmetric encryption (AES-128-CBC with HMAC-SHA256):

```bash
# Generate an encryption key
preonic security encrypt --generate-key

# Encrypt data
preonic security encrypt "secret data" --key "your-key"

# Encrypt a file
preonic security encrypt --file document.txt --key "your-key"

# Decrypt data
preonic security decrypt "encrypted-data" --key "your-key"

# Decrypt a file
preonic security decrypt --file document.enc --key "your-key"
```

**Important**: Save encryption keys securely. They cannot be recovered.

### Hashing

```bash
preonic security hash "data" --algorithm sha256
preonic security hash --file document.txt --algorithm sha512
preonic security hash "data" --verify "expected-hash"
```

Supports all algorithms available in Python's `hashlib`:
`md5`, `sha1`, `sha224`, `sha256`, `sha384`, `sha512`, `blake2b`, `blake2s`,
and more.

### Secure Token Generation

```bash
preonic security token --length 32 --type hex
preonic security token --length 64 --type urlsafe
preonic security token --count 5
```

Token types:
- **hex**: Hexadecimal string (0-9, a-f)
- **urlsafe**: URL-safe base64 (A-Z, a-z, 0-9, -, _)
- **random**: Raw random bytes

### Security Auditing

```bash
preonic security audit /path/to/project
preonic security audit /path/to/project --recursive --secrets
```

Checks for:
- Dangerous file permissions (world-writable, setuid, setgid)
- Exposed secrets (API keys, passwords, tokens in source files)
- Insecure file ownership

### File Permission Analysis

```bash
preonic security permissions /etc/passwd
```

Shows:
- File owner and group
- Octal and symbolic permissions
- Risk assessment for identified permission patterns

## Best Practices

### Passwords

- Use at least 16 characters for important accounts
- Use `--diceware` for memorable passphrases
- Never reuse passwords across services
- Use `preonic password check` to validate strength
- Consider using a password manager for storage

```bash
# Generate a strong passphrase
preonic password generate --diceware --words 6

# Generate a strong random password
preonic password generate --length 32

# Check existing password strength
preonic password strength "your-password"
```

### Encryption

- Always use `--generate-key` to create keys (don't reuse keys)
- Store keys separately from encrypted data
- Use file encryption for sensitive documents
- Verify decryption works before deleting originals

```bash
# Good: Generate a fresh key
KEY=$(preonic security encrypt --generate-key | grep -oP 'Key: \K.*')

# Encrypt
preonic security encrypt --file secrets.txt --key "$KEY"

# Verify decryption works
preonic security decrypt --file secrets.txt.enc --key "$KEY"

# Only then delete the original
rm secrets.txt
```

### Hashing

- Use SHA-256 or better for data integrity checks
- Use `--verify` to confirm hash matches
- Store hashes, not plaintext passwords

```bash
# Verify file integrity
preonic security hash --file download.zip --algorithm sha256
# Compare with published hash

# Verify a hash match
preonic security hash "data" --verify "abc123..."
```

### Permissions Audit

Run regular security audits on your projects:

```bash
# Audit current directory
preonic security audit . --recursive --secrets

# Audit a specific directory
preonic security audit /etc --recursive
```

### Network Security

```bash
# Check open ports
preonic network ports localhost

# Verify DNS resolution
preonic network dns your-domain.com

# Check your public IP
preonic network ip
```

## Exit Codes

| Code | Name | Meaning |
|------|------|---------|
| 0 | OK | Success |
| 1 | GENERAL_ERROR | General error |
| 2 | MISUSE | Command misuse |
| 5 | PERMISSION_DENIED | Permission denied |
| 6 | CONFIG_ERROR | Configuration error |
| 130 | USER_CANCELLED | User cancelled (Ctrl+C) |

## Reporting Vulnerabilities

If you discover a security vulnerability in preonic-cli, please report it
responsibly:

1. **Do not** open a public GitHub issue
2. Email the maintainers directly (if available)
3. Or use GitHub's private vulnerability reporting feature
4. Include: description, steps to reproduce, potential impact
5. Allow reasonable time for a fix before public disclosure

## Cryptographic Details

### Fernet Encryption

- Algorithm: AES-128-CBC
- Authentication: HMAC-SHA256
- Key format: URL-safe base64-encoded 32-byte key
- Implementation: Python `cryptography` library

### Password Generation

- Source of randomness: `secrets` module (uses OS CSPRNG)
- Character sets: uppercase, lowercase, digits, symbols
- Ambiguous characters: O, 0, I, l, 1 (excluded by default)
- Diceware: EFF word list

### Hashing

- Uses Python `hashlib` (backed by OpenSSL)
- Supports: md5, sha1, sha224, sha256, sha384, sha512, blake2b, blake2s
- File hashing reads in chunks for memory efficiency
