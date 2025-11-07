# DIA Quick Start Guide

Get up and running with DIA in 5 minutes!

## Prerequisites

- Python 3.8 or higher
- An Anthropic API key ([get one here](https://console.anthropic.com/))

## Installation

### Option 1: Install from source (recommended for development)

```bash
# Clone the repository
git clone https://github.com/sylviesuite/dia.git
cd dia/cli

# Install with pipx (recommended)
pipx install .

# Or install with pip
pip install .
```

### Option 2: Install directly from GitHub

```bash
pipx install git+https://github.com/sylviesuite/dia.git#subdirectory=cli
```

## Configuration

Set your Anthropic API key:

```bash
export ANTHROPIC_API_KEY=your_api_key_here
```

Add this to your `~/.bashrc` or `~/.zshrc` to make it permanent.

## Your First DIA Command

Let's try DIA on the example file:

```bash
# Navigate to the examples directory
cd examples

# Run DIA in dry-run mode to see what it would do
dia add-checks shop.py:calculate_discount --dry-run
```

You should see a colored diff showing the defensive checks that would be added!

## Apply Changes

If you're happy with the changes:

```bash
# Apply with a backup
dia add-checks shop.py:calculate_discount --apply --backup
```

This will:
1. Create `shop.py.bak` as a backup
2. Add defensive checks to the `calculate_discount` function
3. Show you what was changed

## Try More Examples

```bash
# Add checks to a class method
dia add-checks shop.py:ShoppingCart.add_item --apply

# Add checks to an async function
dia add-checks shop.py:fetch_product_details --apply

# Use a different model
dia add-checks shop.py:validate_email --model claude-3-opus-20240229 --apply
```

## Try the Web UI

Want to try DIA without installing?

```bash
cd ../ui
pnpm install
pnpm dev
```

Visit `http://localhost:5173` and paste your code!

## Common Use Cases

### 1. Add checks to all functions in a file

```bash
# You'll need to run DIA once per function
dia add-checks myfile.py:function1 --apply
dia add-checks myfile.py:function2 --apply
```

### 2. Regenerate checks with --force

```bash
# If you want to regenerate checks
dia add-checks myfile.py:my_function --force --apply
```

### 3. Redact secrets before sending to LLM

```bash
# Use --redact to automatically redact common secret patterns
dia add-checks myfile.py:my_function --redact --apply
```

### 4. Output to stdout for piping

```bash
# Send modified code to stdout
dia add-checks myfile.py:my_function --stdout > modified.py
```

## Troubleshooting

### "Function not found"

Make sure:
- The function name is spelled correctly
- For class methods, use `ClassName.method_name`
- The file path is correct

### "ANTHROPIC_API_KEY not set"

Set your API key:
```bash
export ANTHROPIC_API_KEY=your_key_here
```

### "Failed to parse source"

Make sure your Python file has valid syntax. DIA uses LibCST which requires syntactically correct Python.

## Next Steps

- Read the [full documentation](README.md)
- Check out [contributing guidelines](CONTRIBUTING.md)
- Explore the [examples directory](examples/)
- Try the [web UI](ui/)

## Getting Help

- Open an issue on [GitHub](https://github.com/sylviesuite/dia/issues)
- Check existing issues for solutions
- Read the documentation

Happy instrumenting! 🛡️
