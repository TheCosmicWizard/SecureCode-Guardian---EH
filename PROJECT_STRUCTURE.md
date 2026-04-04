# SecureCode Guardian - Project Structure

This document outlines the clean, organized structure of the SecureCode Guardian application.

## 📁 Directory Structure

```
SecureCode Guardian/
├── 📁 backend/                 # Backend Flask application
│   ├── 📁 routes/             # API route handlers (future modularization)
│   ├── 📁 services/           # Business logic services
│   │   ├── report_service.py  # PDF report generation
│   │   └── __init__.py
│   ├── 📁 utils/              # Utility functions
│   │   ├── security.py        # Security validation utilities
│   │   └── __init__.py
│   ├── app.py                 # Main Flask application
│   └── __init__.py
│
├── 📁 database/               # Database management
│   ├── db_manager.py          # Database operations
│   ├── schema.sql             # Database schema
│   ├── securecode.db          # SQLite database (auto-created)
│   └── __init__.py
│
├── 📁 frontend/               # Frontend web interface
│   ├── 📁 static/             # Static assets
│   │   ├── 📁 css/            # Stylesheets
│   │   │   └── styles.css     # Main stylesheet
│   │   └── 📁 js/             # JavaScript files
│   │       ├── common.js      # Shared utilities
│   │       ├── dashboard.js   # Dashboard functionality
│   │       ├── projects.js    # Projects page functionality
│   │       ├── quick_scan.js  # Quick scan functionality
│   │       └── results.js     # Results display functionality
│   └── 📁 templates/          # HTML templates
│       ├── base.html          # Base template
│       ├── dashboard.html     # Dashboard page
│       ├── projects.html      # Projects management page
│       ├── quick_scan.html    # Quick scan page
│       └── results.html       # Results display page
│
├── 📁 scanner/                # Security scanning engine
│   ├── scanner_engine.py      # Main scanner orchestrator
│   ├── file_scanner.py        # File processing and extraction
│   ├── secret_detector.py     # Secret/credential detection
│   ├── pattern_detector.py    # Vulnerability pattern detection
│   ├── dependency_checker.py  # Dependency vulnerability checking
│   ├── risk_engine.py         # Risk scoring and analysis
│   └── __init__.py
│
├── 📁 tests/                  # Test suite (organized separately)
│   ├── test_scanner.py        # Scanner functionality tests
│   ├── test_api.py            # API endpoint tests
│   ├── README.md              # Test documentation
│   └── __init__.py
│
├── 📁 uploads/                # Temporary upload storage
│   └── .gitkeep               # Keep directory in git
│
├── 📁 reports/                # Generated security reports
│   └── .gitkeep               # Keep directory in git
│
├── 📁 doc/                    # Documentation and assets
│   ├── architecture-diagram.png
│   ├── system-architecture-diagram.png
│   ├── project-proposal.pdf
│   └── screenshots/
│
├── 📄 run.py                  # Application entry point
├── 📄 requirements.txt        # Python dependencies
├── 📄 setup.py                # Package setup configuration
├── 📄 verify_install.py       # Installation verification
├── 📄 .gitignore              # Git ignore rules
├── 📄 README.md               # Main documentation
├── 📄 INSTALL.md              # Installation guide
├── 📄 QUICK_START.md          # Quick start guide
├── 📄 SECURITY.md             # Security guidelines
├── 📄 CONTRIBUTING.md         # Contribution guidelines
├── 📄 FEATURES_SUMMARY.md     # Feature overview
├── 📄 Dockerfile             # Docker configuration
└── 📄 docker-compose.yml     # Docker Compose setup
```

## 🏗️ Architecture Overview

### Backend (Flask)
- **app.py**: Main Flask application with all routes and API endpoints
- **services/**: Business logic separated from route handlers
- **utils/**: Reusable utility functions and security helpers

### Scanner Engine
- **scanner_engine.py**: Orchestrates all scanning operations
- **file_scanner.py**: Handles file extraction and processing
- **secret_detector.py**: Detects hardcoded secrets and credentials
- **pattern_detector.py**: Identifies security vulnerability patterns
- **dependency_checker.py**: Checks for vulnerable dependencies
- **risk_engine.py**: Calculates risk scores and generates recommendations

### Frontend
- **templates/**: Jinja2 HTML templates with Tailwind CSS
- **static/js/**: Modular JavaScript for each page functionality
- **static/css/**: Centralized styling with Tailwind CSS

### Database
- **SQLite**: Lightweight database for project and scan data
- **schema.sql**: Versioned database schema
- **db_manager.py**: Database abstraction layer

## 🧹 Code Organization Principles

### 1. **Separation of Concerns**
- Each module has a single, well-defined responsibility
- Business logic separated from presentation layer
- Database operations abstracted through db_manager

### 2. **Modular Design**
- Scanner components are independent and testable
- Frontend JavaScript is organized by page/functionality
- Services can be easily extended or replaced

### 3. **Clean File Structure**
- No test files in production directories
- All tests organized in dedicated `tests/` folder
- Temporary files properly ignored in `.gitignore`

### 4. **Security First**
- Input validation in security utilities
- File upload restrictions and sanitization
- SQL injection prevention through parameterized queries

## 🚀 Key Features

### Production Ready
- ✅ Proper error handling and logging
- ✅ Input validation and sanitization
- ✅ Multi-core processing optimization
- ✅ Real-time progress tracking
- ✅ Comprehensive security scanning

### Scalable Architecture
- ✅ Modular scanner engine
- ✅ Database abstraction layer
- ✅ RESTful API design
- ✅ Responsive web interface

### Developer Friendly
- ✅ Comprehensive test suite
- ✅ Clear documentation
- ✅ Easy setup and deployment
- ✅ Extensible plugin architecture

## 📝 File Naming Conventions

- **Python files**: `snake_case.py`
- **HTML templates**: `lowercase.html`
- **JavaScript files**: `camelCase.js` or `snake_case.js`
- **CSS files**: `kebab-case.css`
- **Documentation**: `UPPERCASE.md` for main docs, `lowercase.md` for others

## 🔧 Development Guidelines

1. **No test files in production code**
2. **All tests go in `tests/` directory**
3. **Use proper imports and avoid circular dependencies**
4. **Follow PEP 8 for Python code style**
5. **Use meaningful variable and function names**
6. **Add docstrings to all functions and classes**
7. **Handle errors gracefully with proper logging**

This structure ensures maintainability, scalability, and ease of development while keeping the codebase clean and organized.