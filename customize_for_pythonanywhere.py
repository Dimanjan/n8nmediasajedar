#!/usr/bin/env python
"""
PythonAnywhere Configuration Customization Script
This script helps you customize the configuration files with your actual PythonAnywhere username.
"""

import os
import re

def customize_config_files(username):
    """Customize all configuration files with the user's PythonAnywhere username"""
    
    print(f"🔧 Customizing configuration files for username: {username}")
    print("=" * 60)
    
    # Files to customize
    files_to_update = [
        {
            'path': 'media_api/pythonanywhere_settings.py',
            'description': 'PythonAnywhere-specific Django settings'
        },
        {
            'path': 'pythonanywhere_wsgi.py',
            'description': 'WSGI configuration file'
        },
        {
            'path': 'pythonanywhere_env',
            'description': 'Environment configuration file'
        },
        {
            'path': 'deploy_to_pythonanywhere.sh',
            'description': 'Deployment script'
        }
    ]
    
    updated_files = []
    
    for file_info in files_to_update:
        file_path = file_info['path']
        description = file_info['description']
        
        if os.path.exists(file_path):
            try:
                # Read file content
                with open(file_path, 'r') as f:
                    content = f.read()
                
                # Replace username placeholder
                original_content = content
                content = content.replace('yourusername', username)
                
                # Check if changes were made
                if content != original_content:
                    # Write updated content
                    with open(file_path, 'w') as f:
                        f.write(content)
                    
                    updated_files.append(file_path)
                    print(f"✅ Updated: {file_path} ({description})")
                else:
                    print(f"ℹ️  No changes needed: {file_path}")
                    
            except Exception as e:
                print(f"❌ Error updating {file_path}: {e}")
        else:
            print(f"⚠️  File not found: {file_path}")
    
    print("\n" + "=" * 60)
    
    if updated_files:
        print("🎉 Configuration files customized successfully!")
        print(f"📁 Updated {len(updated_files)} files:")
        for file_path in updated_files:
            print(f"   - {file_path}")
        
        print("\n📋 Next steps:")
        print("1. Review the updated configuration files")
        print("2. Follow the deployment guide")
        print("3. Deploy to PythonAnywhere!")
        
    else:
        print("ℹ️  No files were updated.")
    
    return updated_files

def generate_secret_key():
    """Generate a new Django secret key"""
    try:
        from django.core.management.utils import get_random_secret_key
        secret_key = get_random_secret_key()
        print(f"🔑 Generated new SECRET_KEY: {secret_key}")
        return secret_key
    except ImportError:
        print("⚠️  Django not available, cannot generate secret key")
        return None

def main():
    """Main function"""
    print("🐍 PythonAnywhere Configuration Customization")
    print("=" * 60)
    
    # Get username from user
    print("Please enter your PythonAnywhere username:")
    print("(This is the username you use to log in to PythonAnywhere)")
    print()
    
    username = input("Username: ").strip()
    
    if not username:
        print("❌ Username cannot be empty!")
        return
    
    # Validate username format
    if not re.match(r'^[a-zA-Z0-9_]+$', username):
        print("⚠️  Warning: Username contains special characters. This might cause issues.")
        response = input("Continue anyway? (y/N): ").strip().lower()
        if response != 'y':
            print("❌ Aborted.")
            return
    
    print()
    
    # Customize configuration files
    updated_files = customize_config_files(username)
    
    # Generate secret key if Django is available
    print("\n" + "=" * 60)
    print("🔐 Security Configuration")
    print("=" * 60)
    
    secret_key = generate_secret_key()
    if secret_key:
        print("\n📝 Update your .env file with this SECRET_KEY:")
        print(f"SECRET_KEY={secret_key}")
        print("\n⚠️  Important: Keep this secret key secure and never share it!")
    
    print("\n" + "=" * 60)
    print("🎯 Configuration Complete!")
    print("=" * 60)
    
    if updated_files:
        print("✅ Your Media Storage API is now configured for PythonAnywhere!")
        print(f"🌐 It will be available at: https://{username}.pythonanywhere.com")
        print(f"📚 Admin interface: https://{username}.pythonanywhere.com/admin/")
        print(f"🔌 API endpoints: https://{username}.pythonanywhere.com/api/")
        
        print("\n📖 Next steps:")
        print("1. Read: PYTHONANYWHERE_DEPLOYMENT_GUIDE.md")
        print("2. Follow the deployment checklist")
        print("3. Deploy to PythonAnywhere!")
        
    print("\n🚀 Happy deploying!")

if __name__ == "__main__":
    main() 