# Contributing to DIA

Thank you for your interest in contributing to DIA! This document provides guidelines and instructions for contributing.

## Getting Started

1. Fork the repository
2. Clone your fork: `git clone https://github.com/YOUR_USERNAME/dia.git`
3. Create a new branch: `git checkout -b feature/your-feature-name`

## Development Setup

### CLI Development

```bash
cd cli
pip install -e .[dev]
```

### UI Development

```bash
cd ui
pnpm install
pnpm dev
```

## Making Changes

### Code Style

- **Python**: Follow PEP 8. Use `ruff` for linting.
- **TypeScript/React**: Follow standard TypeScript conventions.
- Write clear, descriptive commit messages.

### Testing

Before submitting a PR:

1. **CLI**: Run tests with `pytest tests/`
2. **CLI**: Lint with `ruff check .`
3. **CLI**: Type check with `mypy dia_core/`
4. **UI**: Build successfully with `pnpm build`

### Adding Features

1. Discuss major changes in an issue first
2. Write tests for new functionality
3. Update documentation as needed
4. Keep changes focused and atomic

## Pull Request Process

1. Update the README.md with details of changes if applicable
2. Ensure all tests pass
3. Update documentation
4. Request review from maintainers

## Areas for Contribution

### High Priority

- [ ] Improve LibCST insertion logic for complex cases
- [ ] Add support for more LLM providers (OpenAI, etc.)
- [ ] Enhance mock generator in UI with more patterns
- [ ] Add more comprehensive tests

### Good First Issues

- [ ] Add more example files
- [ ] Improve error messages
- [ ] Add CLI progress indicators
- [ ] Enhance UI styling and UX

### Documentation

- [ ] Add video tutorials
- [ ] Create more usage examples
- [ ] Improve API documentation
- [ ] Add troubleshooting guide

## Code of Conduct

- Be respectful and inclusive
- Welcome newcomers
- Focus on constructive feedback
- Help others learn and grow

## Questions?

Open an issue or start a discussion on GitHub.

## License

By contributing, you agree that your contributions will be licensed under the MIT License.
