# Changelog

All notable changes to PREONIC-CLI are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [1.2.0] — 2026-07-25

### Added

#### New Command Groups
- `scheduler` — Cron-like job scheduling with persistent JSON storage, execution history, and manual triggers
- `backup` — Compressed tar.gz backups with checksum verification, exclude patterns, and restore
- `process` — Process management via psutil: list, inspect, kill, tree, search
- `service` — Cross-platform system service management (systemd/launchctl/sc): list, status, start, stop, restart
- `monitor` — Real-time system monitoring dashboards (system, CPU, memory, disk, network) with Rich Live
- `log` — Log file reading, searching, following, and analysis with gzip support
- `database` — SQLite database inspection, read-only queries, and CSV/JSON export
- `script` — Preonic script runner with variable substitution, command chaining, and `set -e` support
- `pipe` — JSON pipeline transformer with jq-like field extraction, filtering, mapping, sorting, deduplication

#### Expanded Existing Commands
- `env backup` / `env restore` / `env import` / `env snapshot-diff` — environment variable management
- `config backup` / `config restore` / `config migrate` — configuration management
- `security password-audit` / `security certificates` / `security hash-tree` — security analysis tools
- `archive` — password detection, compress-level, Rich progress indicators
- `tree --permissions` / `--sizes` / `--sort` — enhanced directory tree display
- `http --auth` / `--cookie` / `--retry` / `--proxy` / `--insecure` — advanced HTTP client options
- `image batch` — rewritten with directory-based input/output, `--operation`, `--max-width/height`, `--convert`
- `image duplicates` — duplicate image detection
- `json query` — enhanced with bracket syntax, wildcard, and multi-level paths
- `json repair` — fix common JSON errors
- `network ports --start` / `--end` — port range scanning
- `system gpu` / `system temperature` / `system battery-health` — hardware monitoring
- `dev regex-test` / `dev benchmark` / `dev port-check` / `dev dependency-tree` / `dev changelog` — developer tools

### Changed
- Version bumped to 1.2.0
- 910 total tests (up from 823)
- All new code passes ruff and mypy with no `# type: ignore` additions
- JSON command output uses `typer.echo()` instead of `console.print()` to prevent Rich line-wrapping

### Fixed
- `FileService.delete()` now captures `is_dir` before deletion to prevent race conditions
- `random bytes` uses `secrets.token_bytes()` instead of `random.randbytes()` for cryptographic safety
- `benchmark cpu` uses `try/finally` for process pool cleanup
- `hash_file` validates algorithm parameter and checks file existence before hashing
- Port scanner records per-port error states instead of aborting on first failure
- Network DNS/gateway now works cross-platform (Linux, macOS, Windows)
- `benchmark filesystem` always cleans up created files even on error
- Removed duplicate `path` registration in command registry

---

## [1.1.0] — 2026-07-22

### Added

#### New Command Groups
- `math` — Safe expression evaluator, prime numbers, factorial, GCD, LCM, Fibonacci, percentage, base conversion
- `path` — Path normalization, resolution, joining, splitting, existence checks, metadata
- `file` — File management: copy, move, delete, touch, size, checksum, head/tail, find, rename, duplicate, info
- `tree` — Directory tree display with Rich Tree widget, gitignore support, symlink detection, cycle protection
- `archive` — Create/extract zip and tar.gz/bz2/xz archives with progress callbacks
- `http` — HTTP client (GET, POST, PUT, DELETE, HEAD) using stdlib urllib with no external deps
- `date` — Date utilities: today/tomorrow/yesterday, calendar, weekday, add/subtract/diff

#### Expanded Existing Commands
- `json flatten` / `json unflatten` — dot-notation JSON flattening and unflattening
- `text wrap` / `text indent` / `text dedent` / `text replace` — text wrapping, indentation, and find-replace
- `image crop` / `image rotate` / `image flip` / `image grayscale` — image transformations
- `system battery` — battery status detection
- `system users` — logged-in users display
- `system disk` — mounted filesystem usage
- `network whois` — WHOIS lookup via IANA
- `network latency` — TCP connect latency measurement
- `network traceroute` — UDP traceroute with subprocess fallback
- `markdown toc` — table of contents generation
- `markdown lint` — basic Markdown linting
- `markdown stats` — word/line/code statistics

### Fixed
- `MathService` now correctly validates `ast.Load` context nodes (was rejecting valid function calls)
- `system_cmd` function name collision for `users` subcommand (renamed to `users_cmd` internally)
- Archive tar open mode uses Literal-compatible branching for mypy

### Changed
- Version bumped to 1.1.0
- 823 total tests (up from 707)
- All new code passes ruff and mypy with no `# type: ignore` additions

---

## [1.0.2] — 2026-07-21

### Fixed
- `preonic qr decode` now detects missing zbar C library (not just missing Python package) and gives per-distro install instructions
- Fixed `preonic qr` callback exit code (removed conflicting `no_args_is_help=True`)
- Updated error messages to include Fedora and Windows zbar install instructions
- Added test suite for QR commands with mocked pyzbar
- Updated all version strings to 1.0.2

### Changed
- 707 total tests passing

## [1.0.1] — 2026-07-21

### Added
- Shell completion installation: `preonic completion bash --install` (zsh, fish)
- Typo suggestion: "Did you mean?" for mistyped commands
- New commands: `uuid validate`, `hash directory`, `json merge`, `random password`, `network latency`, `system uptime`, `env diff`
- Plugin management: `plugin enable`, `plugin disable`, `plugin update`, `plugin search`
- `doctor repair` — safe automatic fixes
- `cache clean --expired` — delete expired cache entries

### Fixed
- `preonic completion <shell> --install` now correctly installs completions
- Help messages no longer reference unsupported flags
- All help examples execute successfully
- `preonic help <unknown>` now suggests similar command names
- Improved command descriptions for consistency

### Changed
- Updated all version strings to 1.0.1
- Enhanced help system with consistent formatting and better descriptions
- Improved typing across codebase
- Expanded test coverage

## [1.0.0] — 2026-07-20

### Added

#### CLI Framework
- Typer-based CLI with Rich terminal output
- Global `--json` flag for machine-readable output
- Command registration system with `CommandRegistry`
- Context manager (`AppContext`) for shared state
- Consistent error handling via `CommandError` and `ErrorHandler`
- Progress indicators with Rich `Progress`
- Tab-completion registration for Bash, Zsh, Fish
- Plugin system with dynamic command loading
- Doctor command for system diagnostics
- Version and info commands

#### Text Toolkit
- `text transform` — case conversion (upper, lower, title, camel, snake, kebab, pascal, constant, dot, swap, alternating, inverse)
- `text analyze` — statistics (char/word/line/sentence count, reading time, frequency analysis)
- `text convert` — text encodings (hex, base64, rot13, morse, binary, leet, reverse, upside-down)

#### Image Toolkit
- `image info` — EXIF metadata extraction
- `image resize` — resize by dimensions or percentage with fit modes and quality control
- `image convert` — format conversion between common image formats
- `image metadata` — view and strip EXIF/metadata
- Batch processing with recursive directory traversal
- `--preserve-metadata` and `--preserve-date` flags

#### Markdown Toolkit
- `markdown convert` — Markdown to PDF conversion via fpdf2
- `markdown preview` — Rich terminal preview with syntax highlighting
- `markdown reading-time` — estimated reading time calculation
- Custom CSS support for PDF output

#### Password Toolkit
- `password generate` — cryptographically secure passwords with customizable length, character sets
- `password entropy` — Shannon entropy calculation
- `password strength` — zxcvbn-style strength estimation with crack time
- Full Unicode, emoji, and special character support

#### JSON Toolkit
- `json format` — pretty-printing with indent control
- `json validate` — schema validation with detailed error reporting
- `json minify` — compact JSON output
- `json diff` — deep key-value comparison

#### Dev Toolkit
- `dev format` — auto-formatting with Ruff
- `dev lint` — linting with Ruff
- `dev typecheck` — type checking with mypy
- `dev serve` — live-reloading development server
- `dev test` — pytest runner with coverage
- `dev coverage` — coverage report generation
- `dev clean` — cache and build artifact cleanup
- Plugin scaffolding with `dev plugin create`

#### System Toolkit
- `system info` — comprehensive system information (OS, CPU, memory, disks, GPU)
- `system resources` — real-time resource utilization
- `system monitor` — snapshot monitoring
- `system hardware` — CPU, RAM, storage, GPU details
- `system processes` — process listing with search and sort
- `system environment` — environment variable inspection

#### Network Toolkit
- `network ping` — ICMP ping with statistics
- `network dns` — DNS lookups (A, AAAA, CNAME, MX, TXT, NS, SOA, PTR)
- `network ip` — local and public IP address detection
- `network interfaces` — network interface inspection using psutil

#### Security Toolkit
- `security entropy` — password/passphrase entropy analysis
- `security hash` — SHA-256 hashing with HMAC verification
- `security token` — cryptographically secure token generation
- `security encrypt` / `security decrypt` — Fernet (AES-128-CBC + HMAC-SHA256) encryption
- `security audit` — file permission scanning and secret detection
- `security permissions` — detailed file permission analysis

#### Time Toolkit
- `time now` — current date/time in multiple formats
- `time unix` — Unix timestamp conversion
- `time convert` — timezone-aware datetime conversion
- `time timezone` — list and search timezones
- `time countdown` — countdown timer to a target datetime

#### UUID Toolkit
- `uuid v1` — time-based UUID generation
- `uuid v4` — random UUID generation
- `uuid v5` — SHA-1 namespace UUID generation
- `uuid bulk` — batch UUID generation

#### Hash Toolkit
- `hash text` — hash string input with multiple algorithms
- `hash file` — hash file contents
- `hash verify` — verify hashes with HMAC

#### Encode/Decode Toolkit
- `encode base64` / `decode base64` — Base64 encoding and decoding
- `encode url` / `decode url` — URL percent-encoding
- `encode hex` / `decode hex` — hexadecimal encoding

#### Random Toolkit
- `random number` — random number generation with ranges
- `random string` — random string generation
- `random bytes` — random byte generation
- `random color` — random color generation (hex, RGB, HSL)

#### QR Toolkit
- `qr generate` — QR code generation with configurable parameters
- `qr decode` — QR code decoding from image files

#### Diff Toolkit
- `diff text` — line-by-line text comparison
- `diff json` — structured JSON diff
- `diff directory` — recursive directory comparison

#### Environment Toolkit
- `env list` — list environment variables
- `env search` — search environment variables by name/value
- `env export` — export environment to file
- `env compare` — compare environment variable sets

#### Benchmark Toolkit
- `benchmark disk` — disk read/write speed test
- `benchmark cpu` — CPU performance benchmark
- `benchmark memory` — memory allocation benchmark
- `benchmark filesystem` — filesystem operations benchmark

### Documentation
- Professional `docs/` folder with 12 markdown files (index, installation, configuration, commands, developer-guide, architecture, contributing, plugins, faq, troubleshooting, security, examples)
- Production-quality `README.md` with badges, quick start, examples
- `CHANGELOG.md` following Keep a Changelog format
- `CONTRIBUTING.md` with coding standards and PR process
- `SECURITY.md` with vulnerability reporting policy
- `CODE_OF_CONDUCT.md` (Contributor Covenant v2.1)
- `ROADMAP.md` with future plans

### Infrastructure
- GitHub Actions CI workflow (Python 3.11–3.14)
- GitHub Actions release workflow with PyPI publishing
- Issue templates (bug report, feature request)
- Pull request template
- `.github/` directory with complete CI/CD configuration

### Testing
- 632+ passing tests covering all services and commands
- Mocked external dependencies for offline execution
- Edge-case coverage for Unicode, special characters, paths
- Regression tests for password toolkit (symbols, Unicode, emoji)

### Performance
- Lazy imports throughout CLI layer
- Optimized startup time
- Efficient filesystem traversal
- JSON serialization improvements

### Security
- Fernet authenticated encryption (AES-128-CBC + HMAC-SHA256)
- Cryptographically secure random generation
- File permission auditing with dangerous permission detection
- Secret/key exposure scanning
- Entropy-based password strength analysis

### Fixed
- Password command handles all printable ASCII symbols, Unicode, and emoji
- Proper error handling for network failures
- Cross-platform path handling
- Consistent help output across all command groups
