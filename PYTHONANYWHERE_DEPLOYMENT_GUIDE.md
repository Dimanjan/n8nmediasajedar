# PythonAnywhere Deployment Guide

## 🚀 Quick Deployment to PythonAnywhere

This guide will help you deploy the Media Storage API to PythonAnywhere's free tier.

## 📋 Prerequisites

1. **PythonAnywhere Account**: Sign up at [pythonanywhere.com](https://www.pythonanywhere.com)
2. **Git Repository**: Your code should be in a git repository (GitHub, GitLab, etc.)

## 🔧 Step-by-Step Deployment

### 1. Create PythonAnywhere Account

1. Go to [pythonanywhere.com](https://www.pythonanywhere.com)
2. Sign up for a free account
3. Verify your email address

### 2. Access Your PythonAnywhere Dashboard

1. Log in to PythonAnywhere
2. You'll see your dashboard with various tabs

### 3. Upload Your Code

#### Option A: Clone from Git (Recommended)
```bash
# In the "Consoles" tab, open a Bash console
cd ~
git clone https://github.com/yourusername/your-repo.git media_for_n8n
cd media_for_n8n
```

#### Option B: Upload Files
1. Go to the "Files" tab
2. Navigate to your home directory
3. Upload your project files

### 4. Create Virtual Environment

```bash
# In the Bash console
cd ~/media_for_n8n
python3.12 -m venv venv
source venv/bin/activate
```

### 5. Install Dependencies

```bash
# Install PythonAnywhere-specific requirements
pip install -r pythonanywhere_requirements.txt
```

### 6. Configure Environment

```bash
# Copy and edit the environment file
cp pythonanywhere_env .env
nano .env  # or use the Files tab to edit
```

**Important**: Update the `.env` file with:
- Your actual PythonAnywhere username
- A strong SECRET_KEY
- Your actual domain

### 7. Run Initial Setup

```bash
# Activate virtual environment
source venv/bin/activate

# Run migrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Collect static files
python manage.py collectstatic --noinput
```

### 8. Configure Web App

1. Go to the "Web" tab in your PythonAnywhere dashboard
2. Click "Add a new web app"
3. Choose "Manual configuration"
4. Select Python 3.12
5. Set the following:
   - **Source code**: `/home/yourusername/media_for_n8n`
   - **Working directory**: `/home/yourusername/media_for_n8n`
   - **WSGI configuration file**: Edit the WSGI file

### 9. Configure WSGI File

In the WSGI configuration file, replace the content with:

```python
import os
import sys

# Add your project directory to the sys.path
path = '/home/yourusername/media_for_n8n'
if path not in sys.path:
    sys.path.append(path)

# Set environment variable
os.environ['DJANGO_SETTINGS_MODULE'] = 'media_api.pythonanywhere_settings'

# Import Django WSGI application
from django.core.wsgi import get_wsgi_application
application = get_wsgi_application()
```

**Important**: Replace `yourusername` with your actual PythonAnywhere username!

### 10. Reload Web App

1. Click the "Reload" button in the Web tab
2. Wait for the reload to complete

### 11. Test Your API

Your API should now be available at:
- **Main API**: `https://yourusername.pythonanywhere.com/api/`
- **Admin Interface**: `https://yourusername.pythonanywhere.com/admin/`

## 🔒 Security Considerations

### 1. Update Secret Key
```bash
# Generate a new secret key
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

### 2. Environment Variables
- Never commit `.env` files to version control
- Use strong, unique secret keys
- Set DEBUG=False in production

### 3. File Upload Limits
- PythonAnywhere free tier has file size limits
- Adjust `MAX_FILE_SIZE` in settings accordingly

## 📁 File Structure on PythonAnywhere

```
/home/yourusername/
├── media_for_n8n/           # Your project directory
│   ├── media_api/           # Django project
│   ├── media_storage/       # Your app
│   ├── media/               # Uploaded files
│   ├── staticfiles/         # Collected static files
│   ├── manage.py
│   └── requirements.txt
├── venv/                    # Virtual environment
└── .env                     # Environment variables
```

## 🚨 Common Issues & Solutions

### 1. Import Errors
- Ensure your virtual environment is activated
- Check that all dependencies are installed
- Verify the WSGI file path is correct

### 2. Static Files Not Loading
- Run `python manage.py collectstatic --noinput`
- Check that `STATIC_ROOT` is set correctly
- Ensure the web app is reloaded

### 3. Database Errors
- Run `python manage.py migrate`
- Check database file permissions
- Verify the database path in settings

### 4. File Upload Issues
- Check file size limits
- Verify media directory permissions
- Ensure `MEDIA_ROOT` is set correctly

## 🔄 Updating Your App

### 1. Pull Latest Changes
```bash
cd ~/media_for_n8n
git pull origin main
```

### 2. Update Dependencies
```bash
source venv/bin/activate
pip install -r pythonanywhere_requirements.txt
```

### 3. Run Migrations
```bash
python manage.py migrate
python manage.py collectstatic --noinput
```

### 4. Reload Web App
- Go to the Web tab
- Click "Reload"

## 📊 Monitoring

### 1. Error Logs
- Check the "Files" tab for error logs
- Look in `/var/log/` for system logs

### 2. Performance
- Monitor your PythonAnywhere usage
- Check for any resource limitations

## 🆘 Getting Help

1. **PythonAnywhere Documentation**: [help.pythonanywhere.com](https://help.pythonanywhere.com)
2. **Django Documentation**: [docs.djangoproject.com](https://docs.djangoproject.com)
3. **Community Forums**: PythonAnywhere and Django communities

## 🎉 Success!

Once deployed, your Media Storage API will be:
- ✅ Accessible from anywhere on the internet
- ✅ Secure with proper authentication
- ✅ Ready for production use
- ✅ Easy to maintain and update

Remember to:
- Keep your dependencies updated
- Monitor your usage
- Backup your database regularly
- Test thoroughly before making changes

Happy deploying! 🚀
