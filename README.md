# DIA - Defensive Instrumentation Assistant

**DIA** automatically inserts defensive assertions and logging into your Python functions using LLM-generated suggestions.

## What is DIA?

Developers often skip writing defensive checks. DIA reads a function's intent (docstring, name, parameters), asks an LLM for suggested assertions and logging, and inserts them safely and idempotently into your source code.

## Features

- 🛡️ **Automated defensive checks** - Generate assertions and logging for your functions
- 🔄 **Idempotent** - Safe to run multiple times without duplicating checks
- 🎯 **Precise targeting** - Target specific functions or class methods
- 🔒 **Security-aware** - Optional redaction of secrets before sending to LLM
- ✨ **Clean diffs** - See exactly what will change before applying
- 🌐 **Try it online** - Web UI to demo the concept without installing

## Quick Start

### CLI Installation

```bash
# Clone the repository
git clone https://github.com/sylviesuite/dia.git
cd dia/cli

# Install with pipx (recommended)
pipx install .

# Or install with pip
pip install .
```

### Basic Usage

```bash
# Dry run - see what would be added
dia add-checks path/to/file.py:function_name --dry-run

# Apply changes with backup
dia add-checks path/to/file.py:function_name --apply --backup

# Target a class method
dia add-checks path/to/file.py:ClassName.method_name --apply
```

### Configuration

DIA requires an Anthropic API key:

```bash
export ANTHROPIC_API_KEY=your_key_here
```

Or pass it directly:

```bash
dia add-checks file.py:func --api-key your_key_here
```

## CLI Options

```
dia add-checks <path/to/file.py:function_name> [OPTIONS]

Options:
  --apply           Apply changes without confirmation
  --backup          Create .bak backup before modifying
  --dry-run         Show diff without making changes
  --stdout          Print modified source to stdout
  --model MODEL     Override default model (default: claude-3-5-sonnet-latest)
  --api-key KEY     Provide API key directly
  --redact          Redact potential secrets before sending to LLM
  --force           Force regeneration even if markers exist
```

## Web UI

Try DIA in your browser without installing anything:

```bash
cd ui
pnpm install
pnpm dev
```

Visit `http://localhost:5173` to paste code and see a live diff.

## Repository Structure

```
dia/
├─ cli/                 # Python CLI tool
│  ├─ dia.py           # Main CLI entry point
│  ├─ dia_core/        # Core functionality
│  ├─ tests/           # Unit tests
│  └─ pyproject.toml   # Package configuration
├─ ui/                  # Web demo UI
│  ├─ src/             # React components
│  └─ package.json     # Node dependencies
├─ site/                # Landing page
│  └─ index.html
└─ README.md
```

## How It Works

1. **Parse** - DIA uses LibCST to parse your Python file
2. **Generate** - Sends function context to Claude to generate defensive checks
3. **Insert** - Safely inserts PRECHECK blocks at function start and POSTCHECK blocks before returns
4. **Mark** - Adds `# DIA-BEGIN` and `# DIA-END` markers for idempotency

## Example

**Before:**
```python
def calculate_discount(price, discount_percent):
    """Calculate discounted price."""
    return price * (1 - discount_percent / 100)
```

**After:**
```python
def calculate_discount(price, discount_percent):
    """Calculate discounted price."""
    # DIA-BEGIN:calculate_discount
    # PRECHECK: Validate price is positive
    assert price > 0, "Price must be positive"
    # PRECHECK: Validate discount range
    assert 0 <= discount_percent <= 100, "Discount must be between 0 and 100"
    logging.debug("Calculating discount", extra={"price": price, "discount": discount_percent})
    # DIA-END:calculate_discount
    
    # DIA-BEGIN:calculate_discount
    # POSTCHECK: Ensure result is non-negative
    assert (result := price * (1 - discount_percent / 100)) >= 0, "Result cannot be negative"
    # DIA-END:calculate_discount
    return result
```

## Development

### Running Tests

```bash
cd cli
pytest tests/
```

### Linting

```bash
ruff check .
mypy dia_core/
```

## License

MIT License - see LICENSE file for details.

## Contributing

Contributions welcome! Please open an issue or PR.
