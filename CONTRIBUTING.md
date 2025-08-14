# Contributing to Discord Trading Monitor

Thank you for your interest in contributing to the Discord Trading Monitor! This document provides guidelines and information for contributors.

## Table of Contents

- [Code of Conduct](#code-of-conduct)
- [Getting Started](#getting-started)
- [Development Setup](#development-setup)
- [Contributing Guidelines](#contributing-guidelines)
- [Pull Request Process](#pull-request-process)
- [Testing](#testing)
- [Code Style](#code-style)
- [Documentation](#documentation)
- [Reporting Issues](#reporting-issues)

## Code of Conduct

This project follows a Code of Conduct to ensure a welcoming environment for all contributors. By participating, you agree to uphold this code.

### Our Standards

- Use welcoming and inclusive language
- Be respectful of differing viewpoints and experiences
- Gracefully accept constructive criticism
- Focus on what is best for the community
- Show empathy towards other community members

## Getting Started

### Areas for Contribution

We welcome contributions in several areas:

1. **Bug Fixes**: Help identify and fix issues
2. **Feature Development**: Add new functionality
3. **Documentation**: Improve guides, API docs, and examples
4. **Testing**: Write tests and improve coverage
5. **Performance**: Optimize existing code
6. **Security**: Identify and fix security issues

### Good First Issues

Look for issues labeled `good-first-issue` for beginner-friendly tasks:

- Documentation improvements
- Small bug fixes
- Adding unit tests
- Configuration enhancements

## Development Setup

### 1. Fork and Clone

```bash
# Fork the repository on GitHub, then clone your fork
git clone https://github.com/YOUR_USERNAME/discord-trading-monitor.git
cd discord-trading-monitor

# Add the original repository as upstream
git remote add upstream https://github.com/original-owner/discord-trading-monitor.git
```

### 2. Set Up Development Environment

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\\Scripts\\activate

# Install development dependencies
pip install -r requirements.txt
pip install -r requirements-dev.txt

# Install pre-commit hooks
pre-commit install
```

### 3. Create Development Configuration

```bash
# Copy environment template
cp .env.example .env.dev

# Edit with your development settings
# Note: Use test API keys and endpoints for development
```

### 4. Verify Setup

```bash
# Run tests to ensure everything works
python -m pytest tests/

# Run the application
python discord_monitor.py
```

## Contributing Guidelines

### Branch Naming

Use descriptive branch names:

```bash
# Feature branches
git checkout -b feature/add-webhook-support
git checkout -b feature/improve-error-handling

# Bug fix branches  
git checkout -b fix/duplicate-detection-bug
git checkout -b fix/memory-leak-issue

# Documentation branches
git checkout -b docs/api-documentation
git checkout -b docs/installation-guide
```

### Commit Messages

Follow conventional commit format:

```bash
# Format: type(scope): description

# Examples:
git commit -m "feat(parser): add support for options trading messages"
git commit -m "fix(selenium): handle stale element references"
git commit -m "docs(readme): update installation instructions"
git commit -m "test(monitor): add unit tests for trade detection"

# Types:
# feat: A new feature
# fix: A bug fix
# docs: Documentation only changes
# style: Changes that don't affect meaning (white-space, formatting)
# refactor: Code change that neither fixes a bug nor adds a feature
# test: Adding missing tests or correcting existing tests
# chore: Changes to build process or auxiliary tools
```

## Pull Request Process

### 1. Prepare Your Changes

```bash
# Sync with upstream
git fetch upstream
git checkout main
git merge upstream/main

# Create feature branch
git checkout -b feature/your-feature-name

# Make your changes
# ... code, test, commit ...

# Push to your fork
git push origin feature/your-feature-name
```

### 2. Create Pull Request

1. **Title**: Clear, descriptive title
2. **Description**: Include:
   - What changes you made
   - Why you made them
   - How to test the changes
   - Any breaking changes
   - References to related issues

### 3. Pull Request Template

```markdown
## Description
Brief description of changes

## Type of Change
- [ ] Bug fix (non-breaking change that fixes an issue)
- [ ] New feature (non-breaking change that adds functionality)
- [ ] Breaking change (fix or feature that would cause existing functionality to not work as expected)
- [ ] Documentation update

## Testing
- [ ] Tests pass locally
- [ ] Added tests for new functionality
- [ ] Manual testing completed

## Checklist
- [ ] Code follows style guidelines
- [ ] Self-review completed
- [ ] Comments added for complex logic
- [ ] Documentation updated
- [ ] No breaking changes or breaking changes documented
```

### 4. Review Process

- Maintainers will review your PR
- Address feedback promptly
- Keep discussions constructive
- Be patient - reviews take time

## Testing

### Running Tests

```bash
# Run all tests
python -m pytest tests/

# Run with coverage
python -m pytest tests/ --cov=discord_monitor --cov-report=html

# Run specific test
python -m pytest tests/test_trade_parsing.py::TestTradeParsingFunctions::test_normalize_line

# Run integration tests
python -m pytest tests/ -m integration
```

### Writing Tests

1. **Unit Tests**: Test individual functions
2. **Integration Tests**: Test component interactions
3. **Mock External Dependencies**: Use mocks for OpenAI, Discord, etc.

Example test:

```python
import unittest
from unittest.mock import Mock, patch
from discord_monitor import parse_line_with_openai

class TestTradeParsing(unittest.TestCase):
    
    @patch('discord_monitor.openai_client')
    def test_parse_line_success(self, mock_openai):
        # Mock OpenAI response
        mock_response = Mock()
        mock_response.choices[0].message.content = '{"is_trade": true}'
        mock_openai.chat.completions.create.return_value = mock_response
        
        # Test the function
        result = parse_line_with_openai("test message")
        self.assertTrue(result.get("is_trade"))
```

## Code Style

### Python Style Guide

We follow PEP 8 with some modifications:

```python
# Line length: 88 characters (Black default)
# Use Black for formatting
black discord_monitor.py

# Use isort for imports
isort discord_monitor.py

# Use flake8 for linting
flake8 discord_monitor.py
```

### Code Formatting Tools

```bash
# Install development tools
pip install black isort flake8 mypy

# Format code
black .
isort .

# Check linting
flake8 .

# Type checking
mypy discord_monitor.py
```

### Docstring Format

Use Google-style docstrings:

```python
def parse_trade_message(message: str, trader: str) -> dict:
    """Parse a Discord message for trading information.
    
    Args:
        message: The Discord message content
        trader: Username of the trader
        
    Returns:
        Dictionary containing parsed trade information
        
    Raises:
        ValueError: If message format is invalid
        
    Example:
        >>> parse_trade_message("long $AAPL 150", "trader1")
        {"is_trade": True, "ticker": "AAPL", "direction": "LONG"}
    """
```

## Documentation

### Types of Documentation

1. **Code Comments**: For complex logic
2. **Docstrings**: For all public functions/classes
3. **README**: Project overview and quick start
4. **Guides**: Detailed usage instructions
5. **API Docs**: Auto-generated from docstrings

### Documentation Standards

- Keep documentation up-to-date with code changes
- Use clear, concise language
- Include examples where helpful
- Test documentation examples

### Building Documentation

```bash
# Install documentation dependencies
pip install sphinx sphinx-rtd-theme

# Build documentation
cd docs/
make html

# View documentation
open _build/html/index.html
```

## Reporting Issues

### Before Reporting

1. **Search existing issues** to avoid duplicates
2. **Check documentation** for known solutions
3. **Test with latest version** to ensure issue still exists

### Issue Template

```markdown
## Bug Report

**Describe the bug**
Clear description of what the bug is

**To Reproduce**
Steps to reproduce:
1. Go to '...'
2. Click on '....'
3. Scroll down to '....'
4. See error

**Expected behavior**
What you expected to happen

**Environment:**
- OS: [e.g. Windows 10, macOS 12, Ubuntu 20.04]
- Python version: [e.g. 3.9.7]
- Browser: [e.g. Chrome 96.0.4664.110]
- Version: [e.g. 1.2.3]

**Additional context**
Any other context about the problem
```

### Feature Requests

```markdown
## Feature Request

**Is your feature request related to a problem?**
Clear description of the problem

**Describe the solution you'd like**
Clear description of what you want to happen

**Describe alternatives you've considered**
Other solutions you've considered

**Additional context**
Any other context or screenshots
```

## Security

### Reporting Security Issues

**Do not report security vulnerabilities through public GitHub issues.**

Instead:
1. Email security@example.com
2. Include detailed description
3. Wait for response before disclosure

### Security Guidelines

- Never commit API keys or secrets
- Use environment variables for sensitive data
- Validate all user inputs
- Keep dependencies updated

## Recognition

Contributors will be recognized:

- Listed in CONTRIBUTORS.md
- Mentioned in release notes
- GitHub contributor statistics

## Questions?

- **General Questions**: Create a GitHub Discussion
- **Bug Reports**: Create a GitHub Issue  
- **Security Issues**: Email security@example.com
- **Chat**: Join our Discord server

Thank you for contributing to Discord Trading Monitor! 🚀