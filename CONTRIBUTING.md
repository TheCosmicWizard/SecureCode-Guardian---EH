# Contributing to SecureCode Guardian

Thank you for your interest in contributing to SecureCode Guardian! This document provides guidelines for contributing to the project.

## 🚀 Getting Started

### Prerequisites

- Python 3.8 or higher
- Node.js (for frontend development)
- Git

### Development Setup

1. **Clone the repository**
   ```bash
   git clone https://github.com/securecode/guardian.git
   cd guardian
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   pip install -r requirements-dev.txt  # Development dependencies
   ```

4. **Run the application**
   ```bash
   python backend/app.py
   ```

## 🛠️ Development Guidelines

### Code Style

- **Python**: Follow PEP 8 guidelines
- **JavaScript**: Use ES6+ features
- **HTML/CSS**: Use semantic HTML and Tailwind CSS classes
- **Comments**: Write clear, concise comments

### Testing

- Write unit tests for new features
- Ensure all tests pass before submitting PR
- Aim for >80% code coverage

```bash
# Run tests
python -m pytest tests/

# Run with coverage
python -m pytest --cov=backend tests/
```

### Security Considerations

- Never commit secrets or API keys
- Validate all user inputs
- Follow OWASP security guidelines
- Test security features thoroughly

## 📝 Contribution Process

### 1. Issue First

- Check existing issues before creating new ones
- Use issue templates when available
- Provide clear reproduction steps for bugs
- Include system information and logs

### 2. Fork and Branch

```bash
# Fork the repository on GitHub
git clone https://github.com/yourusername/guardian.git
cd guardian

# Create feature branch
git checkout -b feature/your-feature-name
```

### 3. Make Changes

- Keep commits small and focused
- Write clear commit messages
- Follow conventional commit format:
  ```
  type(scope): description
  
  feat(scanner): add new vulnerability detection
  fix(api): resolve upload timeout issue
  docs(readme): update installation instructions
  ```

### 4. Test Your Changes

```bash
# Run all tests
python -m pytest

# Run linting
flake8 backend/ scanner/
black backend/ scanner/

# Test the application manually
python backend/app.py
```

### 5. Submit Pull Request

- Push your branch to your fork
- Create PR with clear title and description
- Link related issues
- Add screenshots for UI changes
- Ensure CI passes

## 🎯 Areas for Contribution

### High Priority

- **New Vulnerability Detectors**: Add detection for new security patterns
- **Language Support**: Extend support for more programming languages
- **Performance**: Optimize scanning speed and memory usage
- **UI/UX**: Improve dashboard and user experience

### Medium Priority

- **Integrations**: CI/CD pipeline integrations
- **Reporting**: Enhanced report formats and exports
- **API**: REST API improvements and documentation
- **Mobile**: Responsive design improvements

### Documentation

- **Tutorials**: Step-by-step guides
- **API Documentation**: Comprehensive API docs
- **Security Guide**: Best practices documentation
- **Deployment**: Production deployment guides

## 🐛 Bug Reports

When reporting bugs, include:

- **Environment**: OS, Python version, browser
- **Steps to Reproduce**: Clear, numbered steps
- **Expected Behavior**: What should happen
- **Actual Behavior**: What actually happens
- **Screenshots**: If applicable
- **Logs**: Relevant error messages

## 💡 Feature Requests

For new features:

- **Use Case**: Why is this needed?
- **Proposed Solution**: How should it work?
- **Alternatives**: Other approaches considered
- **Implementation**: Technical considerations

## 📋 Code Review Process

### For Contributors

- Respond to feedback promptly
- Make requested changes in new commits
- Keep discussions focused and professional
- Test changes thoroughly

### For Reviewers

- Be constructive and specific
- Focus on code quality and security
- Test the changes locally
- Approve when ready

## 🏆 Recognition

Contributors will be:

- Listed in CONTRIBUTORS.md
- Mentioned in release notes
- Invited to join the core team (for significant contributions)

## 📞 Getting Help

- **Discord**: Join our community server
- **GitHub Discussions**: For questions and ideas
- **Email**: dev@securecode.dev for private matters

## 📜 License

By contributing, you agree that your contributions will be licensed under the same license as the project (MIT License).

---

Thank you for contributing to SecureCode Guardian! Together, we're making software more secure. 🛡️