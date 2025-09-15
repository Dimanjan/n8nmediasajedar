#!/usr/bin/env python
"""
Comprehensive API Test Script
This script demonstrates all the functionality of the Media Storage API.
"""

import os
import sys
import django
import requests
import json
from PIL import Image
import io

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'media_api.settings')
django.setup()

from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile

class MediaAPITester:
    def __init__(self, base_url="http://localhost:8000", username="admin", password="admin123"):
        self.base_url = base_url
        self.username = username
        self.password = password
        self.session = requests.Session()
        self.session.auth = (username, password)
        
    def create_test_files(self):
        """Create test files for upload"""
        # Create test image
        image = Image.new('RGB', (100, 100), color='red')
        image_io = io.BytesIO()
        image.save(image_io, format='JPEG')
        image_io.seek(0)
        
        self.test_image = SimpleUploadedFile(
            "test_image.jpg",
            image_io.getvalue(),
            content_type="image/jpeg"
        )
        
        # Create test audio content
        self.test_audio = SimpleUploadedFile(
            "test_audio.mp3",
            b"fake audio content for testing",
            content_type="audio/mpeg"
        )
        
        # Create test video content
        self.test_video = SimpleUploadedFile(
            "test_video.mp4",
            b"fake video content for testing",
            content_type="video/mp4"
        )
    
    def test_authentication(self):
        """Test authentication"""
        print("🔐 Testing Authentication...")
        
        # Test without authentication
        response = requests.get(f"{self.base_url}/api/media/")
        print(f"   Unauthenticated request: {response.status_code} (should be 403)")
        
        # Test with authentication
        response = self.session.get(f"{self.base_url}/api/media/")
        print(f"   Authenticated request: {response.status_code} (should be 200)")
        
        return response.status_code == 200
    
    def test_upload_files(self):
        """Test uploading different types of files"""
        print("\n📤 Testing File Uploads...")
        
        files_uploaded = []
        
        # Upload image
        print("   Uploading image...")
        files = {'file': self.test_image}
        data = {
            'title': 'Test Image',
            'description': 'A test image file',
            'is_public': False
        }
        
        response = self.session.post(f"{self.base_url}/api/media/", files=files, data=data)
        if response.status_code == 201:
            image_data = response.json()
            files_uploaded.append(image_data)
            print(f"   ✅ Image uploaded: {image_data['id']}")
        else:
            print(f"   ❌ Image upload failed: {response.status_code} - {response.text}")
        
        # Upload audio
        print("   Uploading audio...")
        files = {'file': self.test_audio}
        data = {
            'title': 'Test Audio',
            'description': 'A test audio file',
            'is_public': True
        }
        
        response = self.session.post(f"{self.base_url}/api/media/", files=files, data=data)
        if response.status_code == 201:
            audio_data = response.json()
            files_uploaded.append(audio_data)
            print(f"   ✅ Audio uploaded: {audio_data['id']}")
        else:
            print(f"   ❌ Audio upload failed: {response.status_code} - {response.text}")
        
        # Upload video
        print("   Uploading video...")
        files = {'file': self.test_video}
        data = {
            'title': 'Test Video',
            'description': 'A test video file',
            'is_public': False
        }
        
        response = self.session.post(f"{self.base_url}/api/media/", files=files, data=data)
        if response.status_code == 201:
            video_data = response.json()
            files_uploaded.append(video_data)
            print(f"   ✅ Video uploaded: {video_data['id']}")
        else:
            print(f"   ❌ Video upload failed: {response.status_code} - {response.text}")
        
        return files_uploaded
    
    def test_list_files(self, uploaded_files):
        """Test listing files"""
        print("\n📋 Testing File Listing...")
        
        # List all files
        response = self.session.get(f"{self.base_url}/api/media/")
        if response.status_code == 200:
            files = response.json()
            print(f"   ✅ All files: {len(files)} files found")
            for file in files:
                print(f"      - {file['title']} ({file['media_type']}) - {file['file_size_mb']} MB")
        else:
            print(f"   ❌ List files failed: {response.status_code}")
        
        # List my files
        response = self.session.get(f"{self.base_url}/api/media/my_files/")
        if response.status_code == 200:
            files = response.json()
            print(f"   ✅ My files: {len(files)} files found")
        else:
            print(f"   ❌ My files failed: {response.status_code}")
        
        # List public files
        response = self.session.get(f"{self.base_url}/api/media/public_files/")
        if response.status_code == 200:
            files = response.json()
            print(f"   ✅ Public files: {len(files)} files found")
        else:
            print(f"   ❌ Public files failed: {response.status_code}")
        
        # Filter by type
        for media_type in ['image', 'audio', 'video']:
            response = self.session.get(f"{self.base_url}/api/media/by_type/?type={media_type}")
            if response.status_code == 200:
                files = response.json()
                print(f"   ✅ {media_type} files: {len(files)} files found")
            else:
                print(f"   ❌ {media_type} files failed: {response.status_code}")
    
    def test_file_operations(self, uploaded_files):
        """Test file operations (get, update, download)"""
        print("\n🔧 Testing File Operations...")
        
        if not uploaded_files:
            print("   ⚠️  No files to test operations on")
            return
        
        file_id = uploaded_files[0]['id']
        
        # Get file details
        print(f"   Getting details for file: {file_id}")
        response = self.session.get(f"{self.base_url}/api/media/{file_id}/")
        if response.status_code == 200:
            file_data = response.json()
            print(f"   ✅ File details retrieved: {file_data['title']}")
        else:
            print(f"   ❌ Get file details failed: {response.status_code}")
        
        # Update file
        print(f"   Updating file: {file_id}")
        data = {
            'title': 'Updated Test Image',
            'description': 'Updated description',
            'is_public': True
        }
        response = self.session.patch(f"{self.base_url}/api/media/{file_id}/", data=data)
        if response.status_code == 200:
            updated_data = response.json()
            print(f"   ✅ File updated: {updated_data['title']}")
        else:
            print(f"   ❌ Update file failed: {response.status_code}")
        
        # Test download
        print(f"   Testing download for file: {file_id}")
        response = self.session.get(f"{self.base_url}/api/media/{file_id}/download/")
        if response.status_code == 200:
            print(f"   ✅ File download successful: {len(response.content)} bytes")
        else:
            print(f"   ❌ File download failed: {response.status_code}")
        
        # Test stream
        print(f"   Testing stream for file: {file_id}")
        response = self.session.get(f"{self.base_url}/api/media/{file_id}/stream/")
        if response.status_code == 200:
            print(f"   ✅ File stream successful: {len(response.content)} bytes")
        else:
            print(f"   ❌ File stream failed: {response.status_code}")
    
    def test_access_logs(self):
        """Test access logs (admin only)"""
        print("\n📊 Testing Access Logs...")
        
        response = self.session.get(f"{self.base_url}/api/logs/")
        if response.status_code == 200:
            logs = response.json()
            print(f"   ✅ Access logs retrieved: {len(logs)} logs found")
            for log in logs[:3]:  # Show first 3 logs
                print(f"      - {log['media_file']} - {log['access_type']} at {log['accessed_at']}")
        else:
            print(f"   ❌ Access logs failed: {response.status_code}")
    
    def test_error_handling(self):
        """Test error handling"""
        print("\n⚠️  Testing Error Handling...")
        
        # Test invalid file type
        print("   Testing invalid file type...")
        invalid_file = SimpleUploadedFile(
            "test.txt",
            b"invalid content",
            content_type="text/plain"
        )
        
        files = {'file': invalid_file}
        data = {'title': 'Invalid File'}
        
        response = self.session.post(f"{self.base_url}/api/media/", files=files, data=data)
        if response.status_code == 400:
            print("   ✅ Invalid file type properly rejected")
        else:
            print(f"   ❌ Invalid file type not rejected: {response.status_code}")
        
        # Test non-existent file
        print("   Testing non-existent file access...")
        fake_id = "00000000-0000-0000-0000-000000000000"
        response = self.session.get(f"{self.base_url}/api/media/{fake_id}/")
        if response.status_code == 403:
            print("   ✅ Non-existent file properly handled")
        else:
            print(f"   ❌ Non-existent file not handled properly: {response.status_code}")
    
    def cleanup(self, uploaded_files):
        """Clean up uploaded files"""
        print("\n🧹 Cleaning up test files...")
        
        for file_data in uploaded_files:
            file_id = file_data['id']
            response = self.session.delete(f"{self.base_url}/api/media/{file_id}/")
            if response.status_code == 204:
                print(f"   ✅ Deleted file: {file_data['title']}")
            else:
                print(f"   ❌ Failed to delete file: {file_data['title']} - {response.status_code}")
    
    def run_all_tests(self):
        """Run all tests"""
        print("🚀 Starting Media Storage API Tests")
        print("=" * 50)
        
        # Create test files
        self.create_test_files()
        
        # Run tests
        if not self.test_authentication():
            print("❌ Authentication test failed. Stopping tests.")
            return
        
        uploaded_files = self.test_upload_files()
        self.test_list_files(uploaded_files)
        self.test_file_operations(uploaded_files)
        self.test_access_logs()
        self.test_error_handling()
        
        # Cleanup
        self.cleanup(uploaded_files)
        
        print("\n" + "=" * 50)
        print("✅ All tests completed!")

def main():
    """Main function"""
    # Check if server is running
    try:
        response = requests.get("http://localhost:8000/admin/", timeout=5)
        if response.status_code != 200:
            print("❌ Django server is not running on localhost:8000")
            print("Please start the server with: python manage.py runserver")
            return
    except requests.exceptions.RequestException:
        print("❌ Django server is not running on localhost:8000")
        print("Please start the server with: python manage.py runserver")
        return
    
    # Create test user if it doesn't exist
    try:
        user = User.objects.get(username='admin')
    except User.DoesNotExist:
        print("Creating admin user...")
        user = User.objects.create_superuser('admin', 'admin@example.com', 'admin123')
        print("Admin user created: admin/admin123")
    
    # Run tests
    tester = MediaAPITester()
    tester.run_all_tests()

if __name__ == "__main__":
    main() 