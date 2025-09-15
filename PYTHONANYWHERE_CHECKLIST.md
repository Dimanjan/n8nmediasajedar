# PythonAnywhere Deployment Checklist

## 🚀 Pre-Deployment Checklist

### 1. Account Setup
- [ ] PythonAnywhere account created
- [ ] Email verified
- [ ] Username noted (for configuration files)

### 2. Code Preparation
- [ ] Code uploaded to PythonAnywhere (via git or file upload)
- [ ] Virtual environment created
- [ ] Dependencies installed

### 3. Configuration Files
- [ ] `pythonanywhere_env` copied to `.env`
- [ ] Username updated in `.env` file
- [ ] `SECRET_KEY` generated and updated
- [ ] `pythonanywhere_settings.py` username updated
- [ ] `pythonanywhere_wsgi.py` username updated

### 4. Initial Setup
- [ ] Virtual environment activated
- [ ] `python manage.py migrate` run
- [ ] `python manage.py collectstatic --noinput` run
- [ ] Superuser created

### 5. Web App Configuration
- [ ] New web app created in PythonAnywhere dashboard
- [ ] Manual configuration selected
- [ ] Python 3.12 selected
- [ ] Source code path set correctly
- [ ] Working directory set correctly
- [ ] WSGI file configured with correct content

### 6. Final Steps
- [ ] Web app reloaded
- [ ] API tested at `https://yourusername.pythonanywhere.com/api/`
- [ ] Admin interface tested at `https://yourusername.pythonanywhere.com/admin/`

## 🔧 Quick Commands

### Setup Commands
```bash
# Create virtual environment
python3.12 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r pythonanywhere_requirements.txt

# Setup environment
cp pythonanywhere_env .env
# Edit .env with your username and secret key

# Run migrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Collect static files
python manage.py collectstatic --noinput
```

### Update Commands
```bash
# Activate environment
source venv/bin/activate

# Update dependencies
pip install -r pythonanywhere_requirements.txt

# Run migrations
python manage.py migrate

# Collect static files
python manage.py collectstatic --noinput

# Reload web app in PythonAnywhere dashboard
```

## 🚨 Common Issues

### Import Errors
- Check virtual environment is activated
- Verify all dependencies are installed
- Check WSGI file path configuration

### Static Files Not Loading
- Run `collectstatic` command
- Check `STATIC_ROOT` in settings
- Reload web app

### Database Errors
- Run `migrate` command
- Check database file permissions
- Verify database path

### File Upload Issues
- Check file size limits
- Verify media directory permissions
- Check `MEDIA_ROOT` setting

## 📊 Post-Deployment

### Testing
- [ ] API endpoints respond correctly
- [ ] File upload works
- [ ] File download works
- [ ] Admin interface accessible
- [ ] Authentication working

### Monitoring
- [ ] Check error logs
- [ ] Monitor resource usage
- [ ] Test file operations
- [ ] Verify security settings

## 🎯 Success Indicators

✅ **API accessible**: `https://yourusername.pythonanywhere.com/api/`  
✅ **Admin working**: `https://yourusername.pythonanywhere.com/admin/`  
✅ **File uploads working**  
✅ **File downloads working**  
✅ **Authentication required**  
✅ **No import errors in logs**  

## 🆘 Getting Help

- **PythonAnywhere Help**: [help.pythonanywhere.com](https://help.pythonanywhere.com)
- **Django Documentation**: [docs.djangoproject.com](https://docs.djangoproject.com)
- **Community Forums**: PythonAnywhere and Django communities

---

**Remember**: Always test thoroughly before making changes, and keep backups of your database! 