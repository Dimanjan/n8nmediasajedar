# Deployment Guide

This guide covers deploying the Media Storage API to production environments.

## Prerequisites

- Python 3.8+
- PostgreSQL (recommended) or MySQL
- Nginx or Apache
- SSL certificate
- Domain name

## Production Setup

### 1. Environment Configuration

Create a production `.env` file:

```env
DEBUG=False
SECRET_KEY=your-very-secure-secret-key-here
ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com
CORS_ALLOWED_ORIGINS=https://yourdomain.com,https://www.yourdomain.com
MAX_FILE_SIZE=104857600
ALLOWED_IMAGE_TYPES=jpg,jpeg,png,gif,webp
ALLOWED_AUDIO_TYPES=mp3,wav,ogg,m4a
ALLOWED_VIDEO_TYPES=mp4,avi,mov,wmv,flv,webm

# Database
DATABASE_URL=postgresql://user:password@localhost:5432/media_storage

# Redis (for caching)
REDIS_URL=redis://localhost:6379/0

# Email settings
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password
```

### 2. Database Setup

#### PostgreSQL (Recommended)

```bash
# Install PostgreSQL
sudo apt-get update
sudo apt-get install postgresql postgresql-contrib

# Create database and user
sudo -u postgres psql
CREATE DATABASE media_storage;
CREATE USER media_user WITH PASSWORD 'secure_password';
GRANT ALL PRIVILEGES ON DATABASE media_storage TO media_user;
\q
```

Update `settings.py` for PostgreSQL:

```python
import dj_database_url

DATABASES = {
    'default': dj_database_url.config(
        default=config('DATABASE_URL', default='sqlite:///db.sqlite3')
    )
}
```

### 3. Static and Media Files

#### Option A: Local Storage (Development/Testing)

```python
# settings.py
STATIC_ROOT = '/var/www/static/'
MEDIA_ROOT = '/var/www/media/'
```

#### Option B: Cloud Storage (Recommended for Production)

##### AWS S3 Setup

Install boto3:
```bash
pip install boto3 django-storages
```

Update `settings.py`:
```python
# settings.py
INSTALLED_APPS += ['storages']

# AWS S3 Configuration
AWS_ACCESS_KEY_ID = config('AWS_ACCESS_KEY_ID')
AWS_SECRET_ACCESS_KEY = config('AWS_SECRET_ACCESS_KEY')
AWS_STORAGE_BUCKET_NAME = config('AWS_STORAGE_BUCKET_NAME')
AWS_S3_REGION_NAME = config('AWS_S3_REGION_NAME', default='us-east-1')
AWS_S3_FILE_OVERWRITE = False
AWS_DEFAULT_ACL = None
AWS_S3_VERIFY = True

# Use S3 for media files
DEFAULT_FILE_STORAGE = 'storages.backends.s3boto3.S3Boto3Storage'
```

Add to `.env`:
```env
AWS_ACCESS_KEY_ID=your-access-key
AWS_SECRET_ACCESS_KEY=your-secret-key
AWS_STORAGE_BUCKET_NAME=your-bucket-name
AWS_S3_REGION_NAME=us-east-1
```

### 4. Web Server Setup

#### Nginx Configuration

Create `/etc/nginx/sites-available/media-api`:

```nginx
server {
    listen 80;
    server_name yourdomain.com www.yourdomain.com;
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name yourdomain.com www.yourdomain.com;

    # SSL Configuration
    ssl_certificate /path/to/your/certificate.crt;
    ssl_certificate_key /path/to/your/private.key;
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers ECDHE-RSA-AES256-GCM-SHA512:DHE-RSA-AES256-GCM-SHA512:ECDHE-RSA-AES256-GCM-SHA384:DHE-RSA-AES256-GCM-SHA384;
    ssl_prefer_server_ciphers off;

    # Security Headers
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-XSS-Protection "1; mode=block" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header Referrer-Policy "no-referrer-when-downgrade" always;
    add_header Content-Security-Policy "default-src 'self' http: https: data: blob: 'unsafe-inline'" always;

    # Client Max Body Size (for file uploads)
    client_max_body_size 100M;

    # Static Files
    location /static/ {
        alias /var/www/static/;
        expires 1y;
        add_header Cache-Control "public, immutable";
    }

    # Media Files (if using local storage)
    location /media/ {
        alias /var/www/media/;
        expires 1y;
        add_header Cache-Control "public";
    }

    # API and Django
    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_redirect off;
    }
}
```

Enable the site:
```bash
sudo ln -s /etc/nginx/sites-available/media-api /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

### 5. Application Server Setup

#### Gunicorn Configuration

Create `/etc/systemd/system/media-api.service`:

```ini
[Unit]
Description=Media Storage API
After=network.target

[Service]
User=www-data
Group=www-data
WorkingDirectory=/path/to/your/media_for_n8n
Environment="PATH=/path/to/your/venv/bin"
ExecStart=/path/to/your/venv/bin/gunicorn --workers 3 --bind 127.0.0.1:8000 media_api.wsgi:application
ExecReload=/bin/kill -s HUP $MAINPID
Restart=always

[Install]
WantedBy=multi-user.target
```

Start the service:
```bash
sudo systemctl daemon-reload
sudo systemctl start media-api
sudo systemctl enable media-api
```

### 6. Security Hardening

#### Update settings.py for Production

```python
# settings.py

# Security Settings
SECURE_BROWSER_XSS_FILTER = True
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_HSTS_SECONDS = 31536000
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_PRELOAD = True
SECURE_SSL_REDIRECT = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
X_FRAME_OPTIONS = 'DENY'

# Logging
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'verbose': {
            'format': '{levelname} {asctime} {module} {process:d} {thread:d} {message}',
            'style': '{',
        },
    },
    'handlers': {
        'file': {
            'level': 'INFO',
            'class': 'logging.FileHandler',
            'filename': '/var/log/media-api/django.log',
            'formatter': 'verbose',
        },
    },
    'root': {
        'handlers': ['file'],
        'level': 'INFO',
    },
}

# Cache Configuration
CACHES = {
    'default': {
        'BACKEND': 'django.core.cache.backends.redis.RedisCache',
        'LOCATION': config('REDIS_URL', default='redis://127.0.0.1:6379/1'),
    }
}

# Session Configuration
SESSION_ENGINE = 'django.contrib.sessions.backends.cache'
SESSION_CACHE_ALIAS = 'default'
```

#### Firewall Configuration

```bash
# UFW Firewall
sudo ufw allow 22/tcp
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw enable
```

### 7. Monitoring and Logging

#### Install monitoring tools:

```bash
# Install monitoring packages
pip install django-debug-toolbar django-extensions

# For production monitoring
pip install sentry-sdk
```

#### Sentry Integration

```python
# settings.py
import sentry_sdk
from sentry_sdk.integrations.django import DjangoIntegration

sentry_sdk.init(
    dsn=config('SENTRY_DSN'),
    integrations=[DjangoIntegration()],
    traces_sample_rate=1.0,
    send_default_pii=True
)
```

### 8. Backup Strategy

#### Database Backup

Create a backup script `/usr/local/bin/backup-media-api.sh`:

```bash
#!/bin/bash
BACKUP_DIR="/var/backups/media-api"
DATE=$(date +%Y%m%d_%H%M%S)
DB_NAME="media_storage"

# Create backup directory
mkdir -p $BACKUP_DIR

# Database backup
pg_dump $DB_NAME > $BACKUP_DIR/db_backup_$DATE.sql

# Media files backup (if using local storage)
tar -czf $BACKUP_DIR/media_backup_$DATE.tar.gz /var/www/media/

# Keep only last 7 days of backups
find $BACKUP_DIR -name "*.sql" -mtime +7 -delete
find $BACKUP_DIR -name "*.tar.gz" -mtime +7 -delete
```

Make it executable and add to crontab:
```bash
chmod +x /usr/local/bin/backup-media-api.sh
crontab -e
# Add: 0 2 * * * /usr/local/bin/backup-media-api.sh
```

### 9. Performance Optimization

#### Database Optimization

```python
# settings.py
DATABASES = {
    'default': {
        # ... existing config ...
        'CONN_MAX_AGE': 600,  # 10 minutes
        'OPTIONS': {
            'MAX_CONNS': 20,
        },
    }
}
```

#### Static Files Optimization

```bash
# Collect static files
python manage.py collectstatic --noinput

# Compress static files
pip install django-compressor
```

### 10. SSL Certificate (Let's Encrypt)

```bash
# Install Certbot
sudo apt-get install certbot python3-certbot-nginx

# Get certificate
sudo certbot --nginx -d yourdomain.com -d www.yourdomain.com

# Auto-renewal
sudo crontab -e
# Add: 0 12 * * * /usr/bin/certbot renew --quiet
```

### 11. Deployment Checklist

- [ ] Environment variables configured
- [ ] Database migrated and tested
- [ ] Static files collected
- [ ] SSL certificate installed
- [ ] Firewall configured
- [ ] Monitoring set up
- [ ] Backup strategy implemented
- [ ] Logging configured
- [ ] Performance optimized
- [ ] Security headers set
- [ ] Rate limiting configured (optional)
- [ ] Error pages customized

### 12. Maintenance

#### Regular Tasks

1. **Database maintenance**:
   ```bash
   python manage.py dbshell
   VACUUM ANALYZE;
   ```

2. **Log rotation**:
   ```bash
   sudo logrotate /etc/logrotate.d/media-api
   ```

3. **Security updates**:
   ```bash
   pip install --upgrade -r requirements.txt
   ```

4. **Backup verification**:
   ```bash
   # Test restore from backup
   psql media_storage < backup_file.sql
   ```

### 13. Troubleshooting

#### Common Issues

1. **Permission errors**:
   ```bash
   sudo chown -R www-data:www-data /var/www/
   sudo chmod -R 755 /var/www/
   ```

2. **Database connection issues**:
   ```bash
   sudo systemctl status postgresql
   sudo -u postgres psql -c "SELECT * FROM pg_stat_activity;"
   ```

3. **Memory issues**:
   ```bash
   # Monitor memory usage
   htop
   free -h
   ```

4. **Disk space**:
   ```bash
   # Check disk usage
   df -h
   du -sh /var/www/media/
   ```

### 14. Scaling Considerations

#### Horizontal Scaling

1. **Load Balancer**: Use HAProxy or Nginx as load balancer
2. **Multiple Application Servers**: Deploy multiple Gunicorn instances
3. **Database Replication**: Set up PostgreSQL read replicas
4. **CDN**: Use CloudFront or similar for static/media files

#### Vertical Scaling

1. **Increase server resources** (CPU, RAM, disk)
2. **Optimize database queries**
3. **Implement caching strategies**
4. **Use connection pooling**

This deployment guide provides a solid foundation for running the Media Storage API in production. Adjust the configurations based on your specific requirements and infrastructure. 