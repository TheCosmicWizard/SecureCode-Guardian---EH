# SecureCode Guardian - Test Suite

This directory contains all test files for the SecureCode Guardian application.

## Test Structure

- `test_scanner.py` - Tests for scanner engine and detection modules
- `test_api.py` - Tests for API endpoints and functionality
- `test_database.py` - Tests for database operations
- `test_security.py` - Tests for security utilities

## Running Tests

### Run all tests:
```bash
python -m pytest tests/
```

### Run specific test file:
```bash
python tests/test_scanner.py
```

### Run with coverage:
```bash
python -m pytest tests/ --cov=scanner --cov=backend --cov=database
```

## Test Requirements

Make sure the application dependencies are installed:
```bash
pip install -r requirements.txt
```

For development testing, install additional packages:
```bash
pip install pytest pytest-cov
```

## Integration Tests

Some tests require the application to be running. Start the application first:
```bash
python run.py
```

Then run the API tests in another terminal.