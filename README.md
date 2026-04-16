# 🛡️ SecureCode Guardian

**Production-Ready DevSecOps Security Scanner**

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue.svg)](https://python.org)
[![Flask](https://img.shields.io/badge/Flask-2.0%2B-green.svg)](https://flask.palletsprojects.com)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Security](https://img.shields.io/badge/Security-DevSecOps-red.svg)](https://github.com)

SecureCode Guardian is a comprehensive DevSecOps security scanning platform that provides automated security analysis, vulnerability detection, and risk assessment for software projects. Built with Flask and featuring a modern Tailwind CSS interface, it offers real-time scanning capabilities, detailed reporting, and professional-grade security analysis.

## 🎯 Core Features

### 🔍 **Quick Scan**
- **Instant Analysis** - Paste code snippets for immediate security feedback
- **Multi-Language Support** - Python, JavaScript, TypeScript, Java, PHP, C++, C#, Go, Rust, JSON, XML, YAML
- **Real-time Results** - Get security findings within seconds
- **Enhanced UI** - Modern, responsive interface with drag-and-drop file upload
- **Smart Validation** - Comprehensive input validation and error handling

### 📊 **Project-Based Scanning**
- **Version Tracking** - Monitor security improvements across releases
- **Parallel Processing** - Multi-threaded scanning for faster analysis
- **Progress Monitoring** - Real-time scan progress with detailed status updates
- **Comprehensive Reports** - PDF generation with executive summaries

### 🛡️ **Advanced Security Detection**
- **Secret Detection** - API keys, passwords, tokens, and credentials
- **Vulnerability Patterns** - SQL injection, XSS, CSRF, and security anti-patterns
- **Dependency Analysis** - Package vulnerability scanning and risk assessment
- **Risk Scoring** - Automated risk assessment with weighted calculations

### 📈 **Analytics & Reporting**
- **Interactive Dashboard** - Live security metrics and project overview
- **Version Comparison** - Track security improvements over time
- **Export Capabilities** - CSV, JSON, and PDF formats
- **Compliance Ready** - Structured reports for security audits

## 🏗️ How It Works

### Scanning Workflow

```
1. Input Code → 2. Security Analysis → 3. Risk Assessment → 4. Detailed Report
     ↓                    ↓                    ↓                    ↓
 File Upload         Pattern Detection    Severity Scoring    Actionable Results
 Code Paste          Secret Detection     Risk Calculation    Export Options
 Project Archive     Dependency Check     Trend Analysis      PDF Reports
```

### Security Analysis Engine

The scanner employs multiple detection methods:

- **Pattern Matching**: Regex-based vulnerability detection for common security flaws
- **Entropy Analysis**: Statistical analysis to identify potential secrets and keys
- **Dependency Scanning**: Known vulnerability database checks for third-party libraries
- **Risk Engine**: Weighted scoring system that considers severity, impact, and exploitability

### User Interaction Flow

1. **Choose Scan Type**: Quick scan for code snippets or project scan for full applications
2. **Upload/Paste Code**: Drag-and-drop files or paste code directly into the editor
3. **Configure Options**: Select language, enable parallel scanning, set scan depth
4. **Monitor Progress**: Real-time progress updates with detailed status information
5. **Review Results**: Interactive results with filtering, sorting, and detailed findings
6. **Generate Reports**: Professional PDF reports for stakeholders and compliance

## 🏗️ System Architecture

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Frontend      │    │   Flask API      │    │  Scanner Engine │
│                 │    │                  │    │                 │
│ • Dashboard     │◄──►│ • Routes         │◄──►│ • Pattern Det.  │
│ • Projects      │    │ • Services       │    │ • Secret Det.   │
│ • Results       │    │ • Validation     │    │ • Risk Engine   │
│ • Reports       │    │ • Error Handling │    │ • File Scanner  │
└─────────────────┘    └──────────────────┘    └─────────────────┘
         │                        │                        │
         │                        │                        │
         ▼                        ▼                        ▼
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Static Assets │    │   Database       │    │   File System   │
│                 │    │                  │    │                 │
│ • CSS/JS        │    │ • SQLite         │    │ • Uploads       │
│ • Images        │    │ • Projects       │    │ • Reports       │
│ • Templates     │    │ • Scan Results   │    │ • Temp Files    │
└─────────────────┘    └──────────────────┘    └─────────────────┘
```

## 🛠️ Technology Stack

### **Backend**
- **Framework**: Flask 2.0+ (Python web framework)
- **Database**: SQLite (with migration support)
- **Security**: Custom validation and sanitization
- **Processing**: Multi-threaded scanning engine
- **Reports**: ReportLab for PDF generation

### **Frontend**
- **Styling**: Tailwind CSS (utility-first framework)
- **JavaScript**: Vanilla JS with modern ES6+ features
- **Charts**: Chart.js for data visualization
- **Icons**: Font Awesome for consistent iconography
- **Responsive**: Mobile-first design approach

### **Security Engine**
- **Pattern Detection**: Regex-based vulnerability scanning
- **Secret Detection**: Entropy analysis and pattern matching
- **Risk Assessment**: Weighted scoring algorithms
- **File Processing**: Support for 20+ programming languages

## 📁 Project Structure

```
securecode-guardian/
├── app.py                      # Main application entry point
├── routes/                     # Flask blueprints (modular routes)
│   ├── dashboard_routes.py     # Dashboard and UI routes
│   ├── project_routes.py       # Project management routes
│   ├── scan_routes.py          # Scanning operation routes
│   └── report_routes.py        # Report generation routes
├── services/                   # Business logic layer
│   ├── dashboard_service.py    # Dashboard data service
│   ├── project_service.py      # Project management service
│   ├── scan_service.py         # Unified scanning service
│   ├── report_service.py       # Report generation service
│   ├── result_service.py       # Result formatting service
│   └── document_scan_service.py # Document scanning service
├── scanner/                    # Core scanning engine
│   ├── scanner_engine.py       # Main scanner orchestrator
│   ├── secret_detector.py      # Secret detection algorithms
│   ├── pattern_detector.py     # Security pattern matching
│   ├── dependency_checker.py   # Dependency vulnerability analysis
│   ├── file_scanner.py         # File processing utilities
│   └── risk_engine.py          # Risk assessment engine
├── database/                   # Data persistence layer
│   ├── db_manager.py           # Database operations manager
│   ├── schema.sql              # Database schema definition
│   └── migrate_schema.py       # Schema migration utilities
├── utils/                      # Utility modules
│   ├── security.py             # Security validation utilities
│   └── helpers.py              # Common helper functions
├── frontend/                   # User interface
│   ├── templates/              # Jinja2 HTML templates
│   │   ├── base.html           # Base template with navigation
│   │   ├── dashboard.html      # Main dashboard interface
│   │   ├── projects.html       # Project management interface
│   │   ├── results.html        # Scan results viewer
│   │   ├── quick_scan.html     # Quick scan interface
│   │   ├── document_scan.html  # Document scan interface
│   │   └── version_comparison.html # Version comparison interface
│   └── static/                 # Static assets
│       └── js/                 # JavaScript modules
│           ├── common.js       # Common utilities and theme management
│           ├── dashboard.js    # Dashboard functionality
│           ├── projects.js     # Project management
│           ├── results.js      # Results display and filtering
│           ├── quick_scan.js   # Quick scan interface
│           ├── document_scan.js # Document scan interface
│           └── version_comparison.js # Version comparison
├── doc/                        # Project documentation and assets
│   ├── architecture-diagram.png
│   ├── system-architecture-diagram.png
│   └── project-proposal.pdf
├── reports/                    # Generated PDF reports
├── uploads/                    # Temporary file uploads
└── tests/                      # Test suite
    ├── test_api.py             # API endpoint tests
    ├── test_scanner.py         # Scanner engine tests
    └── test_full_functionality.py # Integration tests
```

## 🚀 Quick Start

### Prerequisites

- **Python 3.8 or higher**
- **pip** (Python package manager)
- **4GB RAM minimum** (8GB recommended for large projects)
- **Multi-core CPU** (recommended for parallel scanning)

### Installation

1. **Clone the Repository**
   ```bash
   git clone https://github.com/your-org/securecode-guardian.git
   cd securecode-guardian
   ```

2. **Create Virtual Environment**
   ```bash
   python -m venv venv
   
   # On Windows
   venv\Scripts\activate
   
   # On macOS/Linux
   source venv/bin/activate
   ```

3. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Initialize Database**
   ```bash
   python database/migrate_schema.py
   ```

5. **Start the Application**
   ```bash
   python app.py
   ```

6. **Access the Platform**
   Open your browser and navigate to: `http://localhost:5000`

### Docker Setup (Alternative)

```bash
# Build and run with Docker Compose
docker-compose up --build

# Or build manually
docker build -t securecode-guardian .
docker run -p 5000:5000 securecode-guardian
```

## 💡 Usage Guide

### Quick Scan

Perfect for analyzing code snippets and getting immediate security feedback:

1. **Navigate to Quick Scan** - Click "Quick Scan" in the main navigation
2. **Upload or Paste Code** - Drag-and-drop files or paste code directly
3. **Configure Language** - Auto-detection or manual selection
4. **Run Analysis** - Click "Analyze Code" for instant results
5. **Review Findings** - Interactive results with severity levels and recommendations

**Example Vulnerable Code:**
```python
# This code will trigger multiple security alerts
API_KEY = "sk-1234567890abcdef"  # Hardcoded secret
password = "admin123"            # Weak password

def login(user_input):
    # SQL injection vulnerability
    query = f"SELECT * FROM users WHERE name='{user_input}'"
    return execute_query(query)

def process_data(data):
    # Code injection vulnerability
    return eval(data)
```

### Project Scanning

For comprehensive analysis of entire applications:

1. **Create Project** - Set up a new project in the Projects section
2. **Upload Archive** - Upload ZIP/TAR file containing your project
3. **Configure Scan** - Enable parallel scanning and deep analysis options
4. **Monitor Progress** - Real-time progress updates with detailed status
5. **Review Results** - Comprehensive findings with filtering and export options
6. **Generate Reports** - Professional PDF reports for stakeholders

### Version Comparison

Track security improvements over time:

1. **Upload Multiple Versions** - Add different versions of your project
2. **Compare Results** - Side-by-side comparison of security findings
3. **Track Trends** - Monitor security improvements and regressions
4. **Generate Reports** - Compliance reports showing security progress

## 🔌 API Reference

### Dashboard API
```http
GET /api/dashboard/stats          # Get dashboard statistics
GET /api/system/info              # Get system information
```

### Projects API
```http
GET    /api/projects                    # List all projects
POST   /api/projects                    # Create new project
GET    /api/projects/{id}               # Get project details
PUT    /api/projects/{id}               # Update project
DELETE /api/projects/{id}               # Delete project
GET    /api/projects/{id}/versions      # Get project versions
```

### Scanning API
```http
POST /api/scan/quick                    # Quick content scan
POST /api/scan/document                 # Document file scan
POST /api/scan/project/{id}             # Project scan
GET  /api/scan/{scan_id}/progress       # Get scan progress
GET  /api/versions/{id}/results         # Get scan results
```

### Reports API
```http
GET /api/reports/version/{id}           # Generate PDF report
```

## 🧪 Testing

### Run All Tests
```bash
python -m pytest tests/ -v
```

### Run Specific Tests
```bash
# Test scanner engine
python tests/test_scanner.py

# Test API endpoints
python tests/test_api.py

# Test full functionality
python tests/test_full_functionality.py
```

### Test Coverage
```bash
pip install pytest-cov
python -m pytest tests/ --cov=. --cov-report=html
```

## 🔧 Development

### Code Style
- **PEP 8** compliance for Python code
- **ESLint** configuration for JavaScript
- **Type hints** for better code documentation
- **Docstrings** for all public functions

### Contributing
1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

### Development Setup
```bash
# Install development dependencies
pip install -r requirements-dev.txt

# Run in development mode
export FLASK_ENV=development
python app.py
```

## 📈 Performance & Scalability

### Optimization Features
- **Multi-threaded Processing** - Parallel file scanning
- **Caching System** - Results caching for faster retrieval
- **Database Indexing** - Optimized queries for large datasets
- **Memory Management** - Efficient handling of large files
- **Progress Tracking** - Real-time scan progress updates

### Recommended System Requirements

| Component | Minimum | Recommended |
|-----------|---------|-------------|
| CPU | 2 cores | 4+ cores |
| RAM | 4GB | 8GB+ |
| Storage | 2GB | 10GB+ |
| Python | 3.8+ | 3.9+ |

## 🛡️ Security Considerations

### Built-in Security Features
- **Input Validation** - Comprehensive sanitization of all inputs
- **File Type Validation** - Restricted upload file types
- **Size Limits** - Configurable file size restrictions
- **SQL Injection Prevention** - Parameterized queries
- **XSS Protection** - Output encoding and CSP headers

### Security Best Practices
- Regular dependency updates
- Secure file handling
- Environment variable configuration
- Database backup procedures
- Access logging and monitoring

## 📊 Supported Languages & Frameworks

| Language | Extensions | Frameworks |
|----------|------------|------------|
| Python | `.py` | Django, Flask, FastAPI |
| JavaScript | `.js`, `.ts` | Node.js, React, Vue |
| Java | `.java` | Spring, Struts |
| PHP | `.php` | Laravel, Symfony |
| C/C++ | `.c`, `.cpp`, `.h` | Various |
| Go | `.go` | Gin, Echo |
| Rust | `.rs` | Actix, Rocket |
| Ruby | `.rb` | Rails, Sinatra |

## 🎯 Use Cases

### **For Developers**
- **Pre-commit Security Validation** - Catch vulnerabilities before code reaches production
- **Learning Security Best Practices** - Interactive feedback on secure coding patterns
- **Code Review Assistance** - Automated security analysis during peer reviews
- **Personal Project Audits** - Comprehensive security assessment for side projects

### **For DevOps Teams**
- **CI/CD Pipeline Integration** - Automated security testing in deployment workflows
- **Continuous Security Monitoring** - Track security metrics across releases
- **Compliance Reporting** - Generate audit-ready security documentation
- **Performance Optimization** - Identify security bottlenecks and inefficiencies

### **For Security Teams**
- **Vulnerability Assessment** - Systematic identification of security weaknesses
- **Risk Analysis and Prioritization** - Data-driven security decision making
- **Security Training and Awareness** - Educational tool for development teams
- **Compliance Documentation** - Structured reports for regulatory requirements

### **For Students & Educators**
- **Security Education** - Hands-on learning with real vulnerability examples
- **Academic Project Validation** - Ensure student projects follow security best practices
- **Research and Development** - Platform for security research and experimentation
- **Curriculum Integration** - Teaching tool for cybersecurity courses

## 🔧 Configuration

### Environment Variables

```env
# Application Configuration
SECRET_KEY=your-secret-key-here
FLASK_ENV=development
PORT=5000

# Scanner Configuration
MAX_WORKERS=16                    # Number of parallel scan workers
SCAN_TIMEOUT=300                  # Scan timeout in seconds
QUICK_SCAN_MAX_SIZE=1048576      # Max file size for quick scan (1MB)
PROJECT_SCAN_MAX_SIZE=104857600  # Max file size for project scan (100MB)

# Database Configuration
DATABASE_PATH=database/securecode.db
```

### Performance Tuning

| Setting | Minimum | Recommended | Description |
|---------|---------|-------------|-------------|
| MAX_WORKERS | 2 | CPU cores × 2 | Parallel scan workers |
| SCAN_TIMEOUT | 30 | 300 | Scan timeout (seconds) |
| Memory | 4GB | 8GB+ | System RAM |
| CPU Cores | 2 | 4+ | Processing power |

## 🧪 Testing

### Run All Tests
```bash
python -m pytest tests/ -v
```

### Test Coverage
```bash
pip install pytest-cov
python -m pytest tests/ --cov=. --cov-report=html
```

### Manual Testing
```bash
# Test scanner engine
python tests/test_scanner.py

# Test API endpoints
python tests/test_api.py

# Test full functionality
python tests/test_full_functionality.py
```

## 📊 Supported Languages & Frameworks

| Language | Extensions | Key Features |
|----------|------------|--------------|
| Python | `.py` | Django, Flask, FastAPI patterns |
| JavaScript | `.js`, `.ts` | Node.js, React, Vue vulnerabilities |
| Java | `.java` | Spring, Struts security issues |
| PHP | `.php` | Laravel, Symfony common flaws |
| C/C++ | `.c`, `.cpp`, `.h` | Memory safety, buffer overflows |
| Go | `.go` | Goroutine safety, injection flaws |
| Rust | `.rs` | Memory safety, unsafe blocks |
| Configuration | `.json`, `.xml`, `.yaml` | Secrets, misconfigurations |

## 🚀 Future Roadmap

### Planned Enhancements
- **AI-Enhanced Detection** - Machine learning for advanced vulnerability detection
- **Cloud Integration** - Native AWS, Azure, GCP deployment options
- **GitHub Integration** - Direct repository scanning and PR integration
- **SARIF Support** - Standard format for security analysis results
- **Custom Rules Engine** - User-defined security patterns and policies
- **Team Collaboration** - Multi-user project management and sharing

### Integration Targets
- **CI/CD Platforms**: Jenkins, GitLab CI, GitHub Actions, Azure DevOps
- **Security Tools**: SonarQube, Checkmarx, Veracode integration
- **Communication**: Slack, Teams, Discord notifications
- **Issue Tracking**: JIRA, Azure DevOps, GitHub Issues integration

## 🤝 Contributing

We welcome contributions! Please see our [Contributing Guide](CONTRIBUTING.md) for details on:

- **Code of Conduct** - Community guidelines and expectations
- **Development Process** - How to set up your development environment
- **Pull Request Guidelines** - Standards for code submissions
- **Issue Reporting** - How to report bugs and request features

### Development Setup
```bash
# Install development dependencies
pip install -r requirements-dev.txt

# Run in development mode
export FLASK_ENV=development
python app.py

# Run tests with coverage
python -m pytest tests/ --cov=.
```

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🏆 Acknowledgments

- **Flask Community** - For the excellent web framework and ecosystem
- **Tailwind CSS** - For the utility-first CSS framework enabling rapid UI development
- **Security Research Community** - For vulnerability patterns and detection methodologies
- **Open Source Contributors** - For libraries and tools that make this project possible

---

**Built with ❤️ for secure development**

*SecureCode Guardian - Making security accessible to every developer*