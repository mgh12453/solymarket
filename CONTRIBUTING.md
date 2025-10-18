# Contributing to Solymarket

Thank you for your interest in contributing to Solymarket! This document provides guidelines and information for contributors.

## Getting Started

1. Fork the repository
2. Clone your fork locally
3. Create a new branch for your feature
4. Make your changes
5. Test your changes
6. Submit a pull request

## Development Setup

### Prerequisites
- Node.js 16+
- Python 3.11+
- PostgreSQL 15+
- Redis 7+

### Smart Contracts
```bash
npm install
cp env.example .env
# Edit .env with your configuration
npm run compile
npm run test
```

### Backend
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

## Code Style

### Solidity
- Follow the Solidity style guide
- Use meaningful variable names
- Add comprehensive comments
- Include NatSpec documentation

### Python/Django
- Follow PEP 8 style guide
- Use meaningful variable names
- Add docstrings to functions and classes
- Write comprehensive tests

## Testing

### Smart Contracts
```bash
npm test
```

### Backend
```bash
cd backend
python manage.py test
```

## Pull Request Process

1. Ensure your code follows the style guidelines
2. Add tests for new functionality
3. Update documentation as needed
4. Ensure all tests pass
5. Submit a pull request with a clear description

## Issue Reporting

When reporting issues, please include:
- Clear description of the problem
- Steps to reproduce
- Expected vs actual behavior
- Environment details (OS, Node.js version, etc.)

## Feature Requests

For feature requests, please:
- Describe the feature clearly
- Explain the use case
- Consider the impact on existing functionality
- Provide examples if possible

## Security

If you discover a security vulnerability, please:
- Do not open a public issue
- Email security@solymarket.com
- Include detailed information about the vulnerability

## License

By contributing to Solymarket, you agree that your contributions will be licensed under the MIT License.

## Questions?

Feel free to open an issue for any questions about contributing to Solymarket.
