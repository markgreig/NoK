# Media Monitoring Application - Deployment Guide

This guide provides comprehensive instructions for deploying the Media Monitoring Application in various environments.

## Table of Contents

1. [Development Environment Setup](#development-environment-setup)
2. [Production Deployment](#production-deployment)
3. [Docker Deployment](#docker-deployment)
4. [Cloud Deployment](#cloud-deployment)
5. [Configuration](#configuration)
6. [Monitoring and Maintenance](#monitoring-and-maintenance)
7. [Troubleshooting](#troubleshooting)

## Development Environment Setup

### Prerequisites

- Python 3.8 or higher
- pip and virtualenv
- Git (optional, for version control)
- 4GB RAM minimum (8GB recommended for large datasets)
- 2GB free disk space

### Quick Start

1. **Create Project Directory:**

```bash
mkdir media_monitoring_app
cd media_monitoring_app
```

2. **Set Up Virtual Environment:**

```bash
# Linux/Mac
python3 -m venv venv
source venv/bin/activate

# Windows
python -m venv venv
venv\Scripts\activate
```

3. **Install Dependencies:**

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

4. **Download NLTK Data:**

```bash
python -c "import nltk; nltk.download('punkt'); nltk.download('brown')"
```

5. **Create Required Directories:**

```bash
mkdir -p static/uploads static/reports data
```

6. **Run Development Server:**

```bash
python app.py
```

The application will be available at `http://localhost:5000`

### Development Configuration

Edit `config.py` for development settings:

```python
# Development-specific settings
DEBUG = True
TESTING = False
SECRET_KEY = 'dev-secret-key-change-in-production'
```

## Production Deployment

### Prerequisites

- Ubuntu 20.04 LTS or similar Linux distribution
- Python 3.8+
- Nginx web server
- Supervisor for process management
- SSL certificate (recommended)

### Step 1: Prepare Server

```bash
# Update system packages
sudo apt update && sudo apt upgrade -y

# Install Python and dependencies
sudo apt install python3.8 python3.8-venv python3-pip nginx supervisor -y
```

### Step 2: Set Up Application

```bash
# Create application directory
sudo mkdir -p /var/www/media_monitoring
cd /var/www/media_monitoring

# Clone or copy application files
# ... (copy all application files here)

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
pip install gunicorn

# Download NLTK data
python -c "import nltk; nltk.download('punkt'); nltk.download('brown')"

# Create required directories
mkdir -p static/uploads static/reports data

# Set permissions
sudo chown -R www-data:www-data /var/www/media_monitoring
sudo chmod -R 755 /var/www/media_monitoring
```

### Step 3: Configure Gunicorn

Create `/var/www/media_monitoring/gunicorn_config.py`:

```python
import multiprocessing

# Server socket
bind = "127.0.0.1:8000"
backlog = 2048

# Worker processes
workers = multiprocessing.cpu_count() * 2 + 1
worker_class = "sync"
worker_connections = 1000
timeout = 300
keepalive = 2

# Logging
accesslog = "/var/log/media_monitoring/access.log"
errorlog = "/var/log/media_monitoring/error.log"
loglevel = "info"

# Process naming
proc_name = "media_monitoring"

# Server mechanics
daemon = False
pidfile = "/var/run/media_monitoring.pid"
user = "www-data"
group = "www-data"
tmp_upload_dir = None
```

Create log directory:

```bash
sudo mkdir -p /var/log/media_monitoring
sudo chown www-data:www-data /var/log/media_monitoring
```

### Step 4: Configure Supervisor

Create `/etc/supervisor/conf.d/media_monitoring.conf`:

```ini
[program:media_monitoring]
directory=/var/www/media_monitoring
command=/var/www/media_monitoring/venv/bin/gunicorn app:app -c gunicorn_config.py
user=www-data
autostart=true
autorestart=true
redirect_stderr=true
stdout_logfile=/var/log/media_monitoring/supervisor.log
environment=SECRET_KEY="your-production-secret-key-here"
```

Update supervisor:

```bash
sudo supervisorctl reread
sudo supervisorctl update
sudo supervisorctl start media_monitoring
```

### Step 5: Configure Nginx

Create `/etc/nginx/sites-available/media_monitoring`:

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

    # SSL Configuration (adjust paths to your certificates)
    ssl_certificate /etc/ssl/certs/your-cert.crt;
    ssl_certificate_key /etc/ssl/private/your-key.key;
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;

    # Security headers
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-XSS-Protection "1; mode=block" always;

    # File upload size limit
    client_max_body_size 50M;

    # Logging
    access_log /var/log/nginx/media_monitoring_access.log;
    error_log /var/log/nginx/media_monitoring_error.log;

    # Static files
    location /static {
        alias /var/www/media_monitoring/static;
        expires 30d;
        add_header Cache-Control "public, immutable";
    }

    # Proxy to Gunicorn
    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_redirect off;
        proxy_buffering off;

        # Timeouts for long-running analysis
        proxy_connect_timeout 300s;
        proxy_send_timeout 300s;
        proxy_read_timeout 300s;
    }
}
```

Enable site and restart Nginx:

```bash
sudo ln -s /etc/nginx/sites-available/media_monitoring /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

### Step 6: Set Up SSL (Using Let's Encrypt)

```bash
sudo apt install certbot python3-certbot-nginx -y
sudo certbot --nginx -d your-domain.com
```

### Step 7: Configure Firewall

```bash
sudo ufw allow 'Nginx Full'
sudo ufw allow 'OpenSSH'
sudo ufw enable
```

## Docker Deployment

### Dockerfile

Create `Dockerfile`:

```dockerfile
FROM python:3.9-slim

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Download NLTK data
RUN python -c "import nltk; nltk.download('punkt'); nltk.download('brown')"

# Copy application files
COPY . .

# Create necessary directories
RUN mkdir -p static/uploads static/reports data

# Expose port
EXPOSE 5000

# Set environment variables
ENV FLASK_APP=app.py
ENV PYTHONUNBUFFERED=1

# Run application
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "4", "--timeout", "300", "app:app"]
```

### Docker Compose

Create `docker-compose.yml`:

```yaml
version: '3.8'

services:
  web:
    build: .
    ports:
      - "5000:5000"
    volumes:
      - ./static/uploads:/app/static/uploads
      - ./static/reports:/app/static/reports
    environment:
      - SECRET_KEY=your-production-secret-key
      - FLASK_ENV=production
    restart: unless-stopped

  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf:ro
      - ./static:/var/www/static:ro
    depends_on:
      - web
    restart: unless-stopped
```

### Build and Run

```bash
# Build image
docker build -t media-monitoring .

# Run with Docker Compose
docker-compose up -d

# View logs
docker-compose logs -f

# Stop
docker-compose down
```

## Cloud Deployment

### AWS Elastic Beanstalk

1. **Install EB CLI:**

```bash
pip install awsebcli
```

2. **Initialize EB:**

```bash
eb init -p python-3.8 media-monitoring
```

3. **Create Environment:**

```bash
eb create media-monitoring-env
```

4. **Deploy:**

```bash
eb deploy
```

### Heroku

1. **Create `Procfile`:**

```
web: gunicorn app:app --timeout 300
```

2. **Deploy:**

```bash
heroku create media-monitoring-app
git push heroku main
heroku ps:scale web=1
```

### Google Cloud Platform

1. **Create `app.yaml`:**

```yaml
runtime: python39
entrypoint: gunicorn -b :$PORT app:app --timeout 300

instance_class: F2

automatic_scaling:
  max_instances: 10

env_variables:
  SECRET_KEY: "your-secret-key"
```

2. **Deploy:**

```bash
gcloud app deploy
```

## Configuration

### Environment Variables

Set these environment variables in production:

```bash
export SECRET_KEY="your-secure-random-secret-key"
export FLASK_ENV="production"
export MAX_CONTENT_LENGTH="52428800"  # 50MB in bytes
```

### Production Config

Update `config.py` for production:

```python
import os

class ProductionConfig:
    SECRET_KEY = os.environ.get('SECRET_KEY')
    DEBUG = False
    TESTING = False

    # Security
    SESSION_COOKIE_SECURE = True
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'

    # File uploads
    MAX_CONTENT_LENGTH = 50 * 1024 * 1024
```

## Monitoring and Maintenance

### Log Monitoring

```bash
# Supervisor logs
sudo tail -f /var/log/media_monitoring/supervisor.log

# Nginx access logs
sudo tail -f /var/log/nginx/media_monitoring_access.log

# Nginx error logs
sudo tail -f /var/log/nginx/media_monitoring_error.log
```

### Health Checks

Create a health check endpoint in `app.py`:

```python
@app.route('/health')
def health_check():
    return jsonify({'status': 'healthy'}), 200
```

### Backup Strategy

```bash
# Backup uploaded files
tar -czf uploads_backup_$(date +%Y%m%d).tar.gz static/uploads/

# Backup reports
tar -czf reports_backup_$(date +%Y%m%d).tar.gz static/reports/
```

### Cleanup Old Files

Create a cron job to clean up old files:

```bash
# Add to crontab (crontab -e)
0 2 * * * find /var/www/media_monitoring/static/uploads -mtime +30 -delete
0 2 * * * find /var/www/media_monitoring/static/reports -mtime +30 -delete
```

## Troubleshooting

### Application Won't Start

```bash
# Check supervisor status
sudo supervisorctl status media_monitoring

# Restart application
sudo supervisorctl restart media_monitoring

# Check logs
sudo tail -f /var/log/media_monitoring/error.log
```

### High Memory Usage

- Reduce number of Gunicorn workers
- Implement request timeouts
- Process large files in chunks
- Add swap space if needed

### Slow Performance

- Enable caching
- Optimize database queries
- Increase worker processes
- Use CDN for static files
- Enable compression in Nginx

### Permission Issues

```bash
# Fix permissions
sudo chown -R www-data:www-data /var/www/media_monitoring
sudo chmod -R 755 /var/www/media_monitoring/static
```

## Security Best Practices

1. **Keep dependencies updated:**
   ```bash
   pip list --outdated
   pip install --upgrade package-name
   ```

2. **Use strong SECRET_KEY:**
   ```python
   import secrets
   secrets.token_hex(32)
   ```

3. **Enable HTTPS only**
4. **Implement rate limiting**
5. **Regular security audits**
6. **Keep logs of file uploads**
7. **Implement user authentication** (if needed)

## Performance Tuning

### Gunicorn Workers

```python
# Calculate optimal workers
import multiprocessing
workers = (multiprocessing.cpu_count() * 2) + 1
```

### Nginx Caching

Add to Nginx config:

```nginx
proxy_cache_path /var/cache/nginx levels=1:2 keys_zone=media_cache:10m max_size=1g inactive=60m;
proxy_cache media_cache;
```

## Scaling

### Horizontal Scaling

- Use load balancer (HAProxy, AWS ELB)
- Deploy multiple application instances
- Share upload directory via NFS or S3
- Use Redis for session management

### Vertical Scaling

- Increase server resources (CPU, RAM)
- Optimize worker count
- Enable caching mechanisms

## Support and Maintenance

- Monitor error logs daily
- Review performance metrics weekly
- Update dependencies monthly
- Backup data regularly
- Test disaster recovery procedures

---

For additional support, refer to the main README.md file or check application logs for detailed error messages.
