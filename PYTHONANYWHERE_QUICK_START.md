# 🚀 PythonAnywhere Quick Start Guide

## ⚡ 5-Minute Setup

### 1. **Create PythonAnywhere Account**
- Go to [pythonanywhere.com](https://www.pythonanywhere.com)
- Sign up for free account
- Note your username

### 2. **Customize Configuration**
```bash
# Run the customization script
python customize_for_pythonanywhere.py

# Enter your PythonAnywhere username when prompted
# This will update all configuration files automatically
```

### 3. **Upload Code to PythonAnywhere**
```bash
# In PythonAnywhere Bash console
cd ~
git clone https://github.com/yourusername/your-repo.git media_for_n8n
cd media_for_n8n
```

### 4. **Setup Environment**
```bash
# Create virtual environment
python3.12 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r pythonanywhere_requirements.txt

# Setup environment
cp pythonanywhere_env .env
# Edit .env with your secret key

# Run setup
python manage.py migrate
python manage.py collectstatic --noinput
python manage.py createsuperuser
```

### 5. **Configure Web App**
1. Go to **Web** tab in PythonAnywhere dashboard
2. Click **"Add a new web app"**
3. Choose **"Manual configuration"**
4. Select **Python 3.12**
5. Set paths:
   - Source code: `/home/yourusername/media_for_n8n`
   - Working directory: `/home/yourusername/media_for_n8n`
6. Edit WSGI file with content from `pythonanywhere_wsgi.py`
7. Click **"Reload"**

## 🎯 Your API is Live!

- **API**: `https://yourusername.pythonanywhere.com/api/`
- **Admin**: `https://yourusername.pythonanywhere.com/admin/`

## 📚 Full Documentation

- **Complete Guide**: `PYTHONANYWHERE_DEPLOYMENT_GUIDE.md`
- **Checklist**: `PYTHONANYWHERE_CHECKLIST.md`
- **API Docs**: `API_DOCUMENTATION.md`

## 🔧 Quick Commands

### Update Your App
```bash
cd ~/media_for_n8n
source venv/bin/activate
git pull origin main
pip install -r pythonanywhere_requirements.txt
python manage.py migrate
python manage.py collectstatic --noinput
# Reload in Web tab
```

### Check Logs
```bash
# In PythonAnywhere Files tab
# Navigate to: /var/log/yourusername.pythonanywhere.com.error.log
```

## 🚨 Common Issues

| Issue | Solution |
|-------|----------|
| Import errors | Check virtual environment is activated |
| Static files not loading | Run `collectstatic` and reload web app |
| Database errors | Run `migrate` command |
| File upload issues | Check file size limits and permissions |

## 🆘 Need Help?

- **PythonAnywhere Help**: [help.pythonanywhere.com](https://help.pythonanywhere.com)
- **Django Docs**: [docs.djangoproject.com](https://docs.djangoproject.com)
- **Community Forums**: PythonAnywhere and Django communities

---

**🎉 That's it! Your Media Storage API is now live on the internet!** 