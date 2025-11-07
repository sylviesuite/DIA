# DIA CLI

Command-line interface for the Defensive Instrumentation Assistant.

## Installation

### Using pipx (recommended)

```bash
pipx install .
```

### Using pip

```bash
pip install .
```

### Development installation

```bash
pip install -e .[dev]
```

## Usage

### Basic Usage

```bash
# Dry run - see what would be added
dia add-checks path/to/file.py:function_name --dry-run

# Apply changes
dia add-checks path/to/file.py:function_name --apply

# Apply with backup
dia add-checks path/to/file.py:function_name --apply --backup
```

### Targeting Functions

```bash
# Regular function
dia add-checks myfile.py:my_function --apply

# Class method
dia add-checks myfile.py:MyClass.my_method --apply

# Async function
dia add-checks myfile.py:async_function --apply
```

### Options

- `--apply` - Apply changes without confirmation prompt
- `--backup` - Create a `.bak` backup file before modifying
- `--dry-run` - Show diff without making any changes
- `--stdout` - Print modified source to stdout instead of writing to file
- `--model MODEL` - Override the default AI model (default: claude-3-5-sonnet-latest)
- `--api-key KEY` - Provide Anthropic API key directly (or use ANTHROPIC_API_KEY env var)
- `--redact` - Redact potential secrets before sending code to LLM
- `--force` - Force regeneration even if DIA markers already exist

## Configuration

DIA requires an Anthropic API key. You can provide it in two ways:

1. Environment variable (recommended):
   ```bash
   export ANTHROPIC_API_KEY=your_key_here
   ```

2. Command-line option:
   ```bash
   dia add-checks file.py:func --api-key your_key_here
   ```

## Running Tests

```bash
pytest tests/
```

## Development

### Linting

```bash
ruff check .
```

### Type Checking

```bash
mypy dia_core/
```

## How It Works

1. **Parse**: DIA uses LibCST to parse your Python file
2. **Analyze**: Extracts the target function and its context
3. **Generate**: Sends function info to Claude AI to generate defensive checks
4. **Insert**: Uses LibCST to safely insert checks at the right locations
5. **Mark**: Adds markers (`# DIA-BEGIN` and `# DIA-END`) for idempotency

## Architecture

```
cli/
├── dia.py              # Main CLI entry point
├── dia_core/
│   ├── __init__.py
│   ├── generator.py    # LLM interaction
│   ├── inserter.py     # LibCST-based code insertion
│   ├── redact.py       # Secret redaction
│   └── utils.py        # File operations and diff display
└── tests/              # Unit tests
```

## License

MIT
