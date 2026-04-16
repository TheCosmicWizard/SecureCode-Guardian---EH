# Contributing to SecureCode Guardian

Thank you for your interest in contributing to SecureCode Guardian! This document provides guidelines and information for contributors.

## 🤝 Code of Conduct

By participating in this project, you agree to abide by our Code of Conduct:

- **Be respectful** and inclusive in all interactions
- **Be constructive** when providing feedback
- **Be collaborative** and help others learn
- **Be patient** with newcomers and questions
- **Focus on the code**, not the person

## 🚀 Getting Started

### Prerequisites

- Python 3.8 or higher
- Git for version control
- Basic understanding of Flask and web development
- Familiarity with security concepts (helpful but not required)

### Development Setup

1. **Fork the repository** on GitHub
2. **Clone your fork** locally:
   ```bash
   git clone https://github.com/your-username/securecode-guardian.git
   cd securecode-guardian
   ```

3. **Create a virtual environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

4. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   pip install -r requirements-dev.txt  # Development dependencies
   ```

5. **Initialize the database**:
   ```bash
   python database/migrate_schema.py
   ```

6. **Run tests** to ensure everything works:
   ```bash
   python -m pytest tests/ -v
   ```

## 📝 How to Contribute

### Reporting Issues

Before creating an issue, please:

1. **Search existing issues** to avoid duplicates
2. **Use the issue template** when available
3. **Provide clear reproduction steps** for bugs
4. **Include system information** (OS, Python version, etc.)

#### Bug Reports Should Include:
- Clear, descriptive title
- Steps to reproduce the issue
- Expected vs. actual behavior
- Error messages or logs
- System environment details

#### Feature Requests Should Include:
- Clear description of the proposed feature
- Use case and motivation
- Possible implementation approach
- Any relevant examples or mockups

### Making Changes

1. **Create a feature branch** from `main`:
   ```bash
   git checkout -b feature/your-feature-name
   ```

2. **Make your changes** following our coding standards
3. **Add tests** for new functionality
4. **Update documentation** if needed
5. **Run the test suite**:
   ```bash
   python -m pytest tests/ -v
   ```

6. **Commit your changes** with clear messages:
   ```bash
   git commit -m "Add: Brief description of your changes"
   ```

7. **Push to your fork**:
   ```bash
   git push origin feature/your-feature-name
   ```

8. **Create a Pull Request** on GitHub

## 🎨 Coding Standards

### Python Code Style

We follow **PEP 8** with some specific guidelines:

- **Line length**: 100 characters maximum
- **Imports**: Group imports (standard library, third-party, local)
- **Docstrings**: Use Google-style docstrings
- **Type hints**: Use type hints for function parameters and return values
- **Error handling**: Always handle exceptions appropriately

#### Example:
```python
from typing import Dict, List, Optional
from flask import Blueprint, jsonify, request

def process_scan_results(results: List[Dict], filters: Optional[Dict] = None) -> Dict:
    """
    Process scan results with optional filtering.
    
    Args:
        results: List of scan result dictionaries
        filters: Optional filtering criteria
        
    Returns:
        Processed results dictionary
        
    Raises:
        ValueError: If results format is invalid
    """
    if not results:
        raise ValueError("Results cannot be empty")
    
    # Implementation here
    return processed_results
```

### JavaScript Code Style

- **ES6+** features preferred
- **Consistent naming**: camelCase for variables and functions
- **Error handling**: Always handle async operations properly
- **Comments**: Document complex logic
- **Modular design**: Use classes and modules

#### Example:
```javascript
class ScanManager {
    constructor(options = {}) {
        this.apiUrl = options.apiUrl || '/api';
        this.timeout = options.timeout || 30000;
    }
    
    async startScan(projectId, options) {
        try {
            const response = await this.apiCall(`/scan/project/${projectId}`, {
                method: 'POST',
                body: JSON.stringify(options)
            });
            
            return response.data;
        } catch (error) {
            console.error('Scan failed:', error);
            throw new Error(`Scan failed: ${error.message}`);
        }
    }
}
```

### HTML/CSS Guidelines

- **Semantic HTML**: Use appropriate HTML5 elements
- **Tailwind CSS**: Use utility classes, avoid custom CSS when possible
- **Accessibility**: Include ARIA labels and proper contrast
- **Responsive**: Mobile-first design approach

## 🧪 Testing Guidelines

### Writing Tests

- **Test coverage**: Aim for >80% code coverage
- **Test types**: Unit tests, integration tests, and API tests
- **Test naming**: Descriptive test function names
- **Test isolation**: Each test should be independent

#### Test Structure:
```python
def test_scan_service_quick_scan_success():
    """Test successful quick scan operation."""
    # Arrange
    scan_service = ScanService()
    test_content = "print('Hello, World!')"
    
    # Act
    result = scan_service.quick_scan(test_content, 'test.py')
    
    # Assert
    assert result['success'] is True
    assert 'findings' in result
    assert isinstance(result['findings'], list)
```

### Running Tests

```bash
# Run all tests
python -m pytest tests/ -v

# Run specific test file
python -m pytest tests/test_scanner.py -v

# Run with coverage
python -m pytest tests/ --cov=. --cov-report=html

# Run specific test
python -m pytest tests/test_scanner.py::test_scan_service_quick_scan_success -v
```

## 📚 Documentation

### Code Documentation

- **Docstrings**: All public functions and classes must have docstrings
- **Comments**: Explain complex logic and business rules
- **Type hints**: Use type hints for better code understanding
- **README updates**: Update README.md for new features

### API Documentation

When adding new API endpoints:

1. **Document the endpoint** in the README API section
2. **Include request/response examples**
3. **Document error codes and messages**
4. **Add integration tests**

## 🔄 Pull Request Process

### Before Submitting

- [ ] Code follows style guidelines
- [ ] Tests pass locally
- [ ] New tests added for new functionality
- [ ] Documentation updated if needed
- [ ] No merge conflicts with main branch

### Pull Request Template

```markdown
## Description
Brief description of changes made.

## Type of Change
- [ ] Bug fix (non-breaking change that fixes an issue)
- [ ] New feature (non-breaking change that adds functionality)
- [ ] Breaking change (fix or feature that would cause existing functionality to not work as expected)
- [ ] Documentation update

## Testing
- [ ] Tests pass locally
- [ ] New tests added
- [ ] Manual testing completed

## Checklist
- [ ] Code follows style guidelines
- [ ] Self-review completed
- [ ] Documentation updated
- [ ] No breaking changes (or clearly documented)
```

### Review Process

1. **Automated checks** must pass (tests, linting)
2. **Code review** by at least one maintainer
3. **Manual testing** for significant changes
4. **Documentation review** if applicable
5. **Approval and merge** by maintainer

## 🏗️ Project Structure Guidelines

### Adding New Features

When adding new features, follow this structure:

```
feature/
├── routes/feature_routes.py      # API endpoints
├── services/feature_service.py   # Business logic
├── scanner/feature_detector.py   # Scanning logic (if applicable)
├── frontend/templates/feature.html # UI template
├── frontend/static/js/feature.js # Frontend logic
└── tests/test_feature.py         # Tests
```

### Database Changes

For database schema changes:

1. **Update schema.sql** with new structure
2. **Create migration script** if needed
3. **Update db_manager.py** with new methods
4. **Add tests** for database operations
5. **Document changes** in commit message

## 🐛 Debugging Guidelines

### Common Issues

1. **Database locked**: Ensure proper connection handling
2. **File upload errors**: Check file size limits and permissions
3. **Scan timeouts**: Adjust timeout settings for large files
4. **Memory issues**: Monitor memory usage during scans

### Debugging Tools

- **Flask Debug Mode**: Set `FLASK_ENV=development`
- **Logging**: Use Python logging module
- **Browser DevTools**: For frontend debugging
- **Database Browser**: For SQLite inspection

## 🚀 Release Process

### Version Numbering

We use **Semantic Versioning** (SemVer):
- **MAJOR**: Breaking changes
- **MINOR**: New features (backward compatible)
- **PATCH**: Bug fixes (backward compatible)

### Release Checklist

- [ ] All tests pass
- [ ] Documentation updated
- [ ] Version number updated
- [ ] Changelog updated
- [ ] Security review completed
- [ ] Performance testing done

## 📞 Getting Help

### Communication Channels

- **GitHub Issues**: For bug reports and feature requests
- **GitHub Discussions**: For questions and general discussion
- **Email**: maintainers@securecode-guardian.com

### Response Times

- **Bug reports**: Within 48 hours
- **Feature requests**: Within 1 week
- **Pull requests**: Within 1 week
- **Security issues**: Within 24 hours

## 🏆 Recognition

Contributors will be recognized in:

- **README.md**: Contributors section
- **Release notes**: Major contributions highlighted
- **GitHub**: Contributor badges and statistics

## 📄 License

By contributing to SecureCode Guardian, you agree that your contributions will be licensed under the MIT License.

---

Thank you for contributing to SecureCode Guardian! Your efforts help make software development more secure for everyone. 🛡️