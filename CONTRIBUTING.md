# Contributing to SMRTup

Thank you for your interest in contributing to SMRTup! This document provides guidelines for developers working on this experimental implementation of the IHE-RO SMRT profile.

## 🛠️ Development Setup

### Prerequisites

- Python 3.12 or higher
- [Poetry](https://python-poetry.org/docs/#installation) for dependency management

### Initial Setup

1. Clone the repository:

   ```bash
   git clone https://github.com/ulb-medinfo/smrtup.git
   cd smrtup
   ```

2. Install dependencies with Poetry:

   ```bash
   poetry install --with dev
   ```

3. Install pre-commit hooks:
   ```bash
   poetry run pre-commit install
   ```

## Code Quality Tools

This project uses several tools to maintain code quality:

### Ruff (Linting & Formatting)

- **Line length**: 120 characters
- **Enabled rules**: Error detection (E), Pyflakes (F), and docstring checks (D)
- **Configuration**: See `[tool.ruff]` section in [pyproject.toml](pyproject.toml)

### MyPy (Type Checking)

- **Python version**: 3.12
- **Configuration**: Allows missing imports and untyped definitions for flexibility during development
- **Configuration**: See `[tool.mypy]` section in [pyproject.toml](pyproject.toml)

### Pre-commit Hooks

Pre-commit hooks automatically run on each commit to:

- Run Ruff linting with auto-fix
- Run Ruff formatting
- Run MyPy type checking

## Development Workflow

1. **Create a feature branch** from `main`:

   ```bash
   git checkout main
   git pull origin main
   git checkout -b feature/your-feature-name
   ```

2. **Make your changes** in the codebase

3. **Run tests** (when available):

   ```bash
   poetry run pytest
   ```

4. **Check code quality** manually (optional, as pre-commit will do this):

   ```bash
   poetry run ruff check --fix
   poetry run ruff format
   poetry run mypy .
   ```

5. **Commit your changes** - pre-commit hooks will automatically run:

   ```bash
   git add .
   git commit -m "feat: your descriptive commit message"
   ```

6. **Push your feature branch**:

   ```bash
   git push origin feature/your-feature-name
   ```

7. **Create a Pull Request** to merge into `main`

**Important**: Direct commits to the `main` branch are not allowed. All changes must go through pull requests for code review and to maintain code quality.

## Project Structure

```
smrtup/
├── src/smrtup/              # Main package source code
├── tests/                   # Test files
├── pyproject.toml           # Project configuration and dependencies
├── .pre-commit-config.yaml  # Pre-commit hooks configuration
├── LICENSE                  # Apache License 2.0
├── README.md                # User-focused documentation
└── CONTRIBUTING.md          # This file
```

## Guidelines

- Follow the existing code style enforced by Ruff
- Add appropriate docstrings for new functions and classes
- Write tests for new functionality
- Keep commits focused and atomic
- Use descriptive commit messages following [Conventional Commits](https://www.conventionalcommits.org/) format:
  - `feat:` for new features
  - `fix:` for bug fixes
  - `docs:` for documentation changes
  - `style:` for formatting changes
  - `refactor:` for code refactoring
  - `test:` for adding or updating tests
  - `chore:` for maintenance tasks

## Questions or Issues?

If you have questions about contributing or encounter issues, please open a GitHub issue or reach out to the maintainers.
