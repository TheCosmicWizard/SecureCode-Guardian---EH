# 🚀 SecureCode Guardian - Deployment Guide

This guide provides comprehensive instructions for deploying SecureCode Guardian in various environments, from development to production.

## 📋 Table of Contents

- [Prerequisites](#prerequisites)
- [Development Deployment](#development-deployment)
- [Production Deployment](#production-deployment)
- [Docker Deployment](#docker-deployment)
- [Cloud Deployment](#cloud-deployment)
- [Configuration](#configuration)
- [Security Considerations](#security-considerations)
- [Monitoring & Maintenance](#monitoring--maintenance)
- [Troubleshooting](#troubleshooting)

## 🔧 Prerequisites

### System Requirements

| Component | Minimum | Recommended | Production |
|-----------|---------|-------------|------------|
| **CPU** | 2 cores | 4 cores | 8+ cores |
| **RAM** | 4GB | 8GB | 16GB+ |
| **Storage** | 10GB | 50GB | 100GB+ |
| **Python** | 3.8+ | 3.9+ | 3.10+ |

### Software Dependencies

- **Python 3.8+** with pip
- **Git** for version control
- **SQLite 3** (included with Python)
- **Web server** (Nginx/Apache for production)
- **Process manager** (systemd/supervisor for production)

## 🛠️ Development Deployment

### Quick Setup

```bash
# Clone repository
git clone https://github.com/your-org/securecode-guardian.git
cd securecode-guardian

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Initialize database
python database/migrate_schema.py

# Start development server
python app.py
```

### Development Configuration

Create `.env` file:

```env
# Development Configuration
FLASK_ENV=development
SECRET_KEY=dev-secret-key-change-in-production
DEBUG=True
PORT=5000

# Scanner Settings
MAX_WORKERS=4
SCAN_TIMEOUT=60
QUICK_SCAN_MAX_SIZE=1048576

# Database
DATABASE_PATH=database/securecode.db

# Logging
LOG_LEVEL=DEBUG
```

### Development Features

- **Hot reload** - Automatic restart on code changes
- **Debug mode** - Detailed error messages
- **Development toolbar** - Flask debug toolbar
- **Relaxed security** - CORS enabled for testing

## 🏭 Production Deployment

### 1. Server Preparation

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Python and dependencies
sudo apt install python3 python3-pip python3-venv nginx supervisor -y

# Create application user
sudo useradd -m -s /bin/bash securecode
sudo usermod -aG www-data securecode
```

### 2. Application Setup

```bash
# Switch to application user
sudo su - securecode

# Clone repository
git clone https://github.com/your-org/securecode-guardian.git
cd securecode-guardian

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
pip install gunicorn

# Initialize database
python database/migrate_schema.py

# Set proper permissions
chmod 755 /home/securecode/securecode-guardian
chmod 644 /home/securecode/securecode-guardian/database/securecode.db
```

### 3. Production Configuration

Create `/home/securecode/securecode-guardian/.env`:

```env
# Production Configuration
FLASK_ENV=production
SECRET_KEY=your-super-secret-production-key-here
DEBUG=False
PORT=5000

# Security
SESSION_COOKIE_SECURE=True
SESSION_COOKIE_HTTPONLY=True
PERMANENT_SESSION_LIFETIME=3600

# Scanner Settings
MAX_WORKERS=16
SCAN_TIMEOUT=300
QUICK_SCAN_MAX_SIZE=5242880
PROJECT_SCAN_MAX_SIZE=104857600

# Database
DATABASE_PATH=/home/securecode/securecode-guardian/database/securecode.db

# Logging
LOG_LEVEL=INFO
LOG_FILE=/var/log/securecode/app.log

# File Paths
UPLOAD_FOLDER=/home/securecode/securecode-guardian/uploads
REPORTS_FOLDER=/home/securecode/securecode-guardian/reports
```

### 4. Gunicorn Configuration

Create `/home/securecode/securecode-guardian/gunicorn.conf.py`:

```python
# Gunicorn configuration
bind = "127.0.0.1:5000"
workers = 4
worker_class = "sync"
worker_connections = 1000
max_requests = 1000
max_requests_jitter = 100
timeout = 300
keepalive = 2
preload_app = True
user = "securecode"
group = "www-data"
tmp_upload_dir = None
secure_scheme_headers = {
    'X-FORWARDED-PROTOCOL': 'ssl',
    'X-FORWARDED-PROTO': 'https',
    'X-FORWARDED-SSL': 'on'
}
```

### 5. Supervisor Configuration

Create `/etc/supervisor/conf.d/securecode.conf`:

```ini
[program:securecode]
command=/home/securecode/securecode-guardian/venv/bin/gunicorn -c gunicorn.conf.py app:app
directory=/home/securecode/securecode-guardian
user=securecode
group=www-data
autostart=true
autorestart=true
redirect_stderr=true
stdout_logfile=/var/log/securecode/app.log
stdout_logfile_maxbytes=50MB
stdout_logfile_backups=10
environment=PATH="/home/securecode/securecode-guardian/venv/bin"
```

### 6. Nginx Configuration

Create `/etc/nginx/sites-available/securecode`:

```nginx
server {
    listen 80;
    server_name your-domain.com;
    
    # Redirect HTTP to HTTPS
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name your-domain.com;
    
    # SSL Configuration
    ssl_certificate /path/to/your/certificate.crt;
    ssl_certificate_key /path/to/your/private.key;
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers ECDHE-RSA-AES256-GCM-SHA512:DHE-RSA-AES256-GCM-SHA512:ECDHE-RSA-AES256-GCM-SHA384:DHE-RSA-AES256-GCM-SHA384;
    ssl_prefer_server_ciphers off;
    ssl_session_cache shared:SSL:10m;
    
    # Security Headers
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-XSS-Protection "1; mode=block" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header Referrer-Policy "no-referrer-when-downgrade" always;
    add_header Content-Security-Policy "default-src 'self' http: https: data: blob: 'unsafe-inline'" always;
    
    # File Upload Limits
    client_max_body_size 100M;
    
    # Static Files
    location /static {
        alias /home/securecode/securecode-guardian/frontend/static;
        expires 1y;
        add_header Cache-Control "public, immutable";
    }
    
    # Application
    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_connect_timeout 300s;
        proxy_send_timeout 300s;
        proxy_read_timeout 300s;
    }
}
```

### 7. Start Services

```bash
# Create log directory
sudo mkdir -p /var/log/securecode
sudo chown securecode:www-data /var/log/securecode

# Enable and start services
sudo supervisorctl reread
sudo supervisorctl update
sudo supervisorctl start securecode

# Enable Nginx site
sudo ln -s /etc/nginx/sites-available/securecode /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx

# Enable services on boot
sudo systemctl enable supervisor
sudo systemctl enable nginx
```

## 🐳 Docker Deployment

### Dockerfile

```dockerfile
FROM python:3.10-slim

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create non-root user
RUN useradd -m -u 1000 securecode && \
    chown -R securecode:securecode /app
USER securecode

# Initialize database
RUN python database/migrate_schema.py

# Expose port
EXPOSE 5000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:5000/api/dashboard/stats || exit 1

# Start application
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "4", "app:app"]
```

### Docker Compose

```yaml
version: '3.8'

services:
  securecode:
    build: .
    ports:
      - "5000:5000"
    environment:
      - FLASK_ENV=production
      - SECRET_KEY=${SECRET_KEY}
      - MAX_WORKERS=8
    volumes:
      - ./uploads:/app/uploads
      - ./reports:/app/reports
      - ./database:/app/database
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:5000/api/dashboard/stats"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 40s

  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf
      - ./ssl:/etc/nginx/ssl
    depends_on:
      - securecode
    restart: unless-stopped
```

### Docker Commands

```bash
# Build and start
docker-compose up -d

# View logs
docker-compose logs -f securecode

# Scale application
docker-compose up -d --scale securecode=3

# Update application
docker-compose pull
docker-compose up -d
```

## ☁️ Cloud Deployment

### AWS Deployment

#### Using EC2

1. **Launch EC2 Instance**
   - AMI: Ubuntu 20.04 LTS
   - Instance Type: t3.medium (minimum)
   - Security Group: Allow HTTP (80), HTTPS (443), SSH (22)

2. **Setup Application**
   ```bash
   # Connect to instance
   ssh -i your-key.pem ubuntu@your-instance-ip
   
   # Follow production deployment steps
   ```

3. **Configure Load Balancer** (for high availability)
   - Application Load Balancer
   - Target Group with health checks
   - SSL certificate from ACM

#### Using ECS (Container Service)

1. **Create Task Definition**
2. **Setup ECS Service**
3. **Configure Application Load Balancer**
4. **Setup Auto Scaling**

### Google Cloud Platform

#### Using Compute Engine

Similar to AWS EC2 deployment with GCP-specific configurations.

#### Using Cloud Run

```yaml
# cloudbuild.yaml
steps:
  - name: 'gcr.io/cloud-builders/docker'
    args: ['build', '-t', 'gcr.io/$PROJECT_ID/securecode:$COMMIT_SHA', '.']
  - name: 'gcr.io/cloud-builders/docker'
    args: ['push', 'gcr.io/$PROJECT_ID/securecode:$COMMIT_SHA']
  - name: 'gcr.io/cloud-builders/gcloud'
    args:
      - 'run'
      - 'deploy'
      - 'securecode'
      - '--image'
      - 'gcr.io/$PROJECT_ID/securecode:$COMMIT_SHA'
      - '--region'
      - 'us-central1'
      - '--platform'
      - 'managed'
```

### Azure Deployment

#### Using App Service

1. **Create App Service Plan**
2. **Deploy using Azure CLI**
   ```bash
   az webapp up --name securecode --resource-group myResourceGroup
   ```

## ⚙️ Configuration

### Environment Variables

| Variable | Description | Default | Required |
|----------|-------------|---------|----------|
| `FLASK_ENV` | Environment mode | `production` | Yes |
| `SECRET_KEY` | Flask secret key | - | Yes |
| `DEBUG` | Debug mode | `False` | No |
| `PORT` | Application port | `5000` | No |
| `MAX_WORKERS` | Scanner workers | `8` | No |
| `SCAN_TIMEOUT` | Scan timeout (seconds) | `300` | No |
| `DATABASE_PATH` | Database file path | `database/securecode.db` | No |

### Database Configuration

```python
# Database settings
DATABASE_CONFIG = {
    'path': os.getenv('DATABASE_PATH', 'database/securecode.db'),
    'timeout': 30,
    'check_same_thread': False,
    'isolation_level': None
}
```

### Logging Configuration

```python
# Logging setup
LOGGING_CONFIG = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'default': {
            'format': '[%(asctime)s] %(levelname)s in %(module)s: %(message)s',
        }
    },
    'handlers': {
        'file': {
            'class': 'logging.handlers.RotatingFileHandler',
            'filename': '/var/log/securecode/app.log',
            'maxBytes': 10485760,  # 10MB
            'backupCount': 10,
            'formatter': 'default'
        }
    },
    'root': {
        'level': 'INFO',
        'handlers': ['file']
    }
}
```

## 🔒 Security Considerations

### Application Security

1. **Secret Management**
   ```bash
   # Use environment variables for secrets
   export SECRET_KEY=$(openssl rand -base64 32)
   ```

2. **File Permissions**
   ```bash
   # Set proper permissions
   chmod 600 .env
   chmod 644 database/securecode.db
   chmod 755 uploads/ reports/
   ```

3. **Firewall Configuration**
   ```bash
   # UFW firewall rules
   sudo ufw allow ssh
   sudo ufw allow 'Nginx Full'
   sudo ufw enable
   ```

### SSL/TLS Configuration

1. **Obtain SSL Certificate**
   ```bash
   # Using Let's Encrypt
   sudo certbot --nginx -d your-domain.com
   ```

2. **SSL Security Headers**
   - HSTS (HTTP Strict Transport Security)
   - CSP (Content Security Policy)
   - X-Frame-Options
   - X-Content-Type-Options

### Database Security

1. **Backup Strategy**
   ```bash
   # Daily backup script
   #!/bin/bash
   DATE=$(date +%Y%m%d_%H%M%S)
   cp /home/securecode/securecode-guardian/database/securecode.db \
      /backup/securecode_$DATE.db
   ```

2. **Access Control**
   - Restrict database file permissions
   - Regular security updates
   - Monitor access logs

## 📊 Monitoring & Maintenance

### Health Checks

```python
# Health check endpoint
@app.route('/health')
def health_check():
    return {
        'status': 'healthy',
        'timestamp': datetime.utcnow().isoformat(),
        'version': '1.0.0'
    }
```

### Monitoring Setup

1. **Application Metrics**
   - Response time monitoring
   - Error rate tracking
   - Resource usage monitoring

2. **Log Monitoring**
   ```bash
   # Monitor application logs
   tail -f /var/log/securecode/app.log
   
   # Monitor Nginx logs
   tail -f /var/log/nginx/access.log
   ```

3. **System Monitoring**
   - CPU and memory usage
   - Disk space monitoring
   - Network connectivity

### Backup Strategy

```bash
#!/bin/bash
# Backup script - /home/securecode/backup.sh

DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_DIR="/backup/securecode"

# Create backup directory
mkdir -p $BACKUP_DIR

# Backup database
cp /home/securecode/securecode-guardian/database/securecode.db \
   $BACKUP_DIR/database_$DATE.db

# Backup reports
tar -czf $BACKUP_DIR/reports_$DATE.tar.gz \
   /home/securecode/securecode-guardian/reports/

# Clean old backups (keep 30 days)
find $BACKUP_DIR -name "*.db" -mtime +30 -delete
find $BACKUP_DIR -name "*.tar.gz" -mtime +30 -delete
```

### Update Procedure

```bash
#!/bin/bash
# Update script - /home/securecode/update.sh

cd /home/securecode/securecode-guardian

# Backup current version
cp -r . ../securecode-guardian-backup-$(date +%Y%m%d)

# Pull latest changes
git pull origin main

# Update dependencies
source venv/bin/activate
pip install -r requirements.txt

# Run database migrations if needed
python database/migrate_schema.py

# Restart application
sudo supervisorctl restart securecode

# Test application
curl -f http://localhost:5000/health || echo "Health check failed!"
```

## 🔧 Troubleshooting

### Common Issues

1. **Application Won't Start**
   ```bash
   # Check logs
   sudo supervisorctl tail securecode
   
   # Check configuration
   python -c "from app import app; print('Config OK')"
   ```

2. **Database Locked Error**
   ```bash
   # Check database permissions
   ls -la database/securecode.db
   
   # Check for zombie processes
   ps aux | grep python
   ```

3. **High Memory Usage**
   ```bash
   # Monitor memory usage
   htop
   
   # Adjust worker count
   # Edit gunicorn.conf.py: workers = 2
   ```

4. **Slow Scan Performance**
   ```bash
   # Check system resources
   iostat -x 1
   
   # Adjust scanner settings
   # Reduce MAX_WORKERS in .env
   ```

### Log Analysis

```bash
# Application errors
grep -i error /var/log/securecode/app.log

# Performance issues
grep -i "slow\|timeout" /var/log/securecode/app.log

# Security events
grep -i "unauthorized\|forbidden" /var/log/nginx/access.log
```

### Performance Tuning

1. **Database Optimization**
   ```sql
   -- Analyze database performance
   PRAGMA optimize;
   PRAGMA integrity_check;
   ```

2. **Application Tuning**
   - Adjust worker count based on CPU cores
   - Optimize scanner thread pool size
   - Configure appropriate timeouts

3. **System Tuning**
   ```bash
   # Increase file descriptor limits
   echo "securecode soft nofile 65536" >> /etc/security/limits.conf
   echo "securecode hard nofile 65536" >> /etc/security/limits.conf
   ```

## 📞 Support

For deployment issues:

- **Documentation**: Check this guide and README.md
- **Issues**: GitHub issue tracker
- **Email**: deployment-support@securecode-guardian.com

---

**Deployment completed successfully! 🎉**

Your SecureCode Guardian instance is now ready for production use.