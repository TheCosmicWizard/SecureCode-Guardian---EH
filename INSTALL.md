# 🛡️ SecureCode Guardian - Installation Guide

## 📋 Prerequisites

### System Requirements
- **Python**: 3.8 or higher
- **RAM**: Minimum 2GB, Recommended 4GB+
- **Storage**: 1GB free space
- **OS**: Windows, macOS, or Linux

### Required Software
- Python 3.8+ with pip
- Git (for cloning repository)
- Web browser (Chrome, Firefox, Safari, Edge)

## 🚀 Quick Start (5 minutes)

### 1. Clone Repository
```bash
git clone https://github.com/securecode/guardian.git
cd guardian
```

### 2. Install Dependencies
```bash
# Create virtual environment (recommended)
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install requirements
pip install -r requirements.txt
```

### 3. Run Application
```bash
python backend/app.py
```

### 4. Open Dashboard
Open your browser and go to: **http://localhost:5000**

## 🔧 Detailed Installation

### Option 1: Standard Installation

1. **Download Source Code**
   ```bash
   git clone https://github.com/securecode/guardian.git
   cd guardian
   ```

2. **Setup Python Environment**
   ```bash
   # Check Python version
   python --version  # Should be 3.8+
   
   # Create virtual environment
   python -m venv securecode_env
   
   # Activate environment
   # Windows:
   securecode_env\Scripts\activate
   # macOS/Linux:
   source securecode_env/bin/activate
   ```

3. **Install Dependencies**
   ```bash
   # Upgrade pip
   python -m pip install --upgrade pip
   
   # Install requirements
   pip install -r requirements.txt
   ```

4. **Verify Installation**
   ```bash
   python test_app.py
   ```

5. **Start Application**
   ```bash
   python run.py
   ```

### Option 2: Docker Installation

1. **Install Docker**
   - Download from [docker.com](https://www.docker.com/get-started)

2. **Run with Docker Compose**
   ```bash
   git clone https://github.com/securecode/guardian.git
   cd guardian
   docker-compose up -d
   ```

3. **Access Application**
   - Open: http://localhost:5000

### Option 3: Development Installation

1. **Clone and Setup**
   ```bash
   git clone https://github.com/securecode/guardian.git
   cd guardian
   python -m venv dev_env
   source dev_env/bin/activate  # or dev_env\Scripts\activate on Windows
   ```

2. **Install Development Dependencies**
   ```bash
   pip install -r requirements.txt
   pip install -r requirements-dev.txt  # If available
   ```

3. **Run in Development Mode**
   ```bash
   export FLASK_ENV=development  # or set FLASK_ENV=development on Windows
   python backend/app.py
   ```

## 🐳 Docker Deployment

### Simple Docker Run
```bash
# Build image
docker build -t securecode-guardian .

# Run container
docker run -p 5000:5000 -v $(pwd)/uploads:/app/uploads securecode-guardian
```

### Docker Compose (Recommended)
```bash
# Start services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

## ⚙️ Configuration

### Environment Variables
Create a `.env` file in the root directory:

```env
# Application
SECRET_KEY=your-secret-key-here
FLASK_ENV=production
PORT=5000

# Security
MAX_CONTENT_LENGTH=52428800  # 50MB
UPLOAD_FOLDER=uploads

# Database
DATABASE_PATH=database/securecode.db

# Scanning
MAX_WORKERS=4
SCAN_TIMEOUT=300
```

### Production Configuration

1. **Set Secret Key**
   ```bash
   export SECRET_KEY="your-very-secure-secret-key"
   ```

2. **Configure Reverse Proxy** (Nginx example)
   ```nginx
   server {
       listen 80;
       server_name your-domain.com;
       
       location / {
           proxy_pass http://localhost:5000;
           proxy_set_header Host $host;
           proxy_set_header X-Real-IP $remote_addr;
       }
   }
   ```

3. **Enable HTTPS**
   - Use Let's Encrypt or your SSL certificate
   - Configure SSL in your reverse proxy

## 🔍 Verification

### Test Installation
```bash
# Run test suite
python test_app.py

# Check web interface
curl http://localhost:5000

# Test API endpoint
curl http://localhost:5000/api/dashboard/stats
```

### Expected Output
- ✅ All imports successful
- ✅ Database initialized
- ✅ Scanner components working
- ✅ Web interface accessible

## 🚨 Troubleshooting

### Common Issues

#### 1. Python Version Error
```
Error: Python 3.8+ required
```
**Solution**: Install Python 3.8 or higher from [python.org](https://python.org)

#### 2. Permission Denied
```
Error: Permission denied writing to uploads/
```
**Solution**: 
```bash
chmod 755 uploads/
chmod 755 reports/
```

#### 3. Port Already in Use
```
Error: Address already in use
```
**Solution**: 
```bash
# Find process using port 5000
lsof -i :5000  # macOS/Linux
netstat -ano | findstr :5000  # Windows

# Kill process or use different port
export PORT=5001
```

#### 4. Module Import Error
```
ModuleNotFoundError: No module named 'flask'
```
**Solution**:
```bash
# Ensure virtual environment is activated
pip install -r requirements.txt
```

#### 5. Database Error
```
Error: Unable to open database file
```
**Solution**:
```bash
# Create database directory
mkdir -p database
python -c "from database.db_manager import DatabaseManager; DatabaseManager()"
```

### Performance Issues

#### Slow Scanning
- Reduce `MAX_WORKERS` in configuration
- Increase system RAM
- Use SSD storage

#### High Memory Usage
- Limit file upload size
- Process smaller projects
- Restart application periodically

## 📱 Platform-Specific Notes

### Windows
- Use PowerShell or Command Prompt
- Activate venv: `venv\Scripts\activate`
- Use `python` instead of `python3`

### macOS
- Install via Homebrew: `brew install python`
- May need Xcode command line tools
- Use `python3` explicitly

### Linux
- Install python3-venv: `sudo apt install python3-venv`
- May need build tools: `sudo apt install build-essential`
- Check firewall settings for port 5000

## 🔄 Updates

### Update Application
```bash
# Pull latest changes
git pull origin main

# Update dependencies
pip install -r requirements.txt --upgrade

# Restart application
python run.py
```

### Database Migration
```bash
# Backup current database
cp database/securecode.db database/securecode.db.backup

# Run migration (if needed)
python -c "from database.db_manager import DatabaseManager; DatabaseManager()"
```

## 🆘 Getting Help

### Documentation
- **README.md**: Overview and features
- **CONTRIBUTING.md**: Development guide
- **SECURITY.md**: Security information

### Support Channels
- **GitHub Issues**: Bug reports and feature requests
- **Discussions**: Questions and community help
- **Email**: support@securecode.dev

### Logs and Debugging
```bash
# Enable debug mode
export FLASK_ENV=development

# View application logs
tail -f logs/app.log

# Check system resources
htop  # Linux/macOS
taskmgr  # Windows
```

---

🎉 **Congratulations!** SecureCode Guardian is now installed and ready to secure your code!

Visit http://localhost:5000 to start scanning your projects.