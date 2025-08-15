# Contributing to AI Trading Bot

We love your input! We want to make contributing to this project as easy and transparent as possible, whether it's:

- Reporting a bug
- Discussing the current state of the code
- Submitting a fix
- Proposing new features
- Becoming a maintainer

## Development Process

We use GitHub to host code, track issues and feature requests, and accept pull requests.

## Pull Requests

1. Fork the repo and create your branch from `main`.
2. If you've added code that should be tested, add tests.
3. If you've changed APIs, update the documentation.
4. Ensure the test suite passes.
5. Make sure your code lints.
6. Issue that pull request!

## Any contributions you make will be under the MIT Software License

In short, when you submit code changes, your submissions are understood to be under the same [MIT License](http://choosealicense.com/licenses/mit/) that covers the project. Feel free to contact the maintainers if that's a concern.

## Report bugs using Github's [issues](https://github.com/yourusername/AI-Trading-Bot/issues)

We use GitHub issues to track public bugs. Report a bug by [opening a new issue](https://github.com/yourusername/AI-Trading-Bot/issues/new); it's that easy!

## Write bug reports with detail, background, and sample code

**Great Bug Reports** tend to have:

- A quick summary and/or background
- Steps to reproduce
  - Be specific!
  - Give sample code if you can
- What you expected would happen
- What actually happens
- Notes (possibly including why you think this might be happening, or stuff you tried that didn't work)

## Development Setup

1. Clone the repository
```bash
git clone https://github.com/yourusername/AI-Trading-Bot.git
cd AI-Trading-Bot
```

2. Create a virtual environment
```bash
python3 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

3. Install dependencies
```bash
pip install -r requirements.txt
```

4. Copy and configure settings
```bash
cp config_mt5.py.example config_mt5.py
# Edit config_mt5.py with your settings
```

## Coding Standards

- Use meaningful variable names
- Add comments for complex logic
- Follow PEP 8 style guidelines
- Add docstrings to functions and classes
- Keep functions focused and small

## Testing

Run tests before submitting:
```bash
python -m pytest tests/
```

## Feature Requests

We welcome feature requests! Please:

1. Check if the feature already exists
2. Open an issue with the `enhancement` label
3. Describe the feature and why it would be useful
4. Provide examples of how it would work

## Security

Please report security vulnerabilities privately to the maintainers before opening public issues.

## License

By contributing, you agree that your contributions will be licensed under its MIT License.

## References

This document was adapted from the open-source contribution guidelines for [Facebook's Draft](https://github.com/facebook/draft-js/blob/a9316a723f9e918afde44dea68b5f9f39b7d9b00/CONTRIBUTING.md)
