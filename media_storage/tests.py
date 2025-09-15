from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
import os
import tempfile
from PIL import Image
import io

from .models import MediaFile, MediaAccessLog


class MediaStorageTestCase(APITestCase):
    def setUp(self):
        """Set up test data"""
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.admin_user = User.objects.create_superuser(
            username='admin',
            email='admin@example.com',
            password='admin123'
        )
        
        # Create test image
        self.test_image = self.create_test_image()
        self.test_audio = self.create_test_audio()
        self.test_video = self.create_test_video()
    
    def create_test_image(self):
        """Create a test image file"""
        image = Image.new('RGB', (100, 100), color='red')
        image_io = io.BytesIO()
        image.save(image_io, format='JPEG')
        image_io.seek(0)
        return SimpleUploadedFile(
            "test_image.jpg",
            image_io.getvalue(),
            content_type="image/jpeg"
        )
    
    def create_test_audio(self):
        """Create a test audio file"""
        audio_content = b'fake audio content'
        return SimpleUploadedFile(
            "test_audio.mp3",
            audio_content,
            content_type="audio/mpeg"
        )
    
    def create_test_video(self):
        """Create a test video file"""
        video_content = b'fake video content'
        return SimpleUploadedFile(
            "test_video.mp4",
            video_content,
            content_type="video/mp4"
        )
    
    def test_upload_image(self):
        """Test uploading an image file"""
        self.client.force_authenticate(user=self.user)
        
        data = {
            'file': self.test_image,
            'title': 'Test Image',
            'description': 'A test image',
            'is_public': False
        }
        
        response = self.client.post('/api/media/', data, format='multipart')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        
        media_file = MediaFile.objects.get(id=response.data['id'])
        self.assertEqual(media_file.title, 'Test Image')
        self.assertEqual(media_file.media_type, 'image')
        self.assertEqual(media_file.user, self.user)
        self.assertFalse(media_file.is_public)
    
    def test_upload_audio(self):
        """Test uploading an audio file"""
        self.client.force_authenticate(user=self.user)
        
        data = {
            'file': self.test_audio,
            'title': 'Test Audio',
            'description': 'A test audio file',
            'is_public': True
        }
        
        response = self.client.post('/api/media/', data, format='multipart')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        
        media_file = MediaFile.objects.get(id=response.data['id'])
        self.assertEqual(media_file.title, 'Test Audio')
        self.assertEqual(media_file.media_type, 'audio')
        self.assertTrue(media_file.is_public)
    
    def test_upload_video(self):
        """Test uploading a video file"""
        self.client.force_authenticate(user=self.user)
        
        data = {
            'file': self.test_video,
            'title': 'Test Video',
            'description': 'A test video file',
            'is_public': False
        }
        
        response = self.client.post('/api/media/', data, format='multipart')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        
        media_file = MediaFile.objects.get(id=response.data['id'])
        self.assertEqual(media_file.title, 'Test Video')
        self.assertEqual(media_file.media_type, 'video')
    
    def test_upload_without_authentication(self):
        """Test that upload requires authentication"""
        data = {
            'file': self.test_image,
            'title': 'Test Image',
        }
        
        response = self.client.post('/api/media/', data, format='multipart')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
    
    def test_list_media_files(self):
        """Test listing media files"""
        self.client.force_authenticate(user=self.user)
        
        # Create some test files
        MediaFile.objects.create(
            user=self.user,
            title='Private File',
            file=self.test_image,
            media_type='image',
            file_size=1024,
            mime_type='image/jpeg',
            is_public=False
        )
        
        MediaFile.objects.create(
            user=self.admin_user,
            title='Public File',
            file=self.test_audio,
            media_type='audio',
            file_size=2048,
            mime_type='audio/mpeg',
            is_public=True
        )
        
        response = self.client.get('/api/media/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)  # Should see both files
    
    def test_my_files_endpoint(self):
        """Test the my_files endpoint"""
        self.client.force_authenticate(user=self.user)
        
        # Create files for different users
        MediaFile.objects.create(
            user=self.user,
            title='My File',
            file=self.test_image,
            media_type='image',
            file_size=1024,
            mime_type='image/jpeg'
        )
        
        MediaFile.objects.create(
            user=self.admin_user,
            title='Admin File',
            file=self.test_audio,
            media_type='audio',
            file_size=2048,
            mime_type='audio/mpeg'
        )
        
        response = self.client.get('/api/media/my_files/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)  # Should only see own file
        self.assertEqual(response.data[0]['title'], 'My File')
    
    def test_public_files_endpoint(self):
        """Test the public_files endpoint"""
        self.client.force_authenticate(user=self.user)
        
        # Create public and private files
        MediaFile.objects.create(
            user=self.user,
            title='Public File',
            file=self.test_image,
            media_type='image',
            file_size=1024,
            mime_type='image/jpeg',
            is_public=True
        )
        
        MediaFile.objects.create(
            user=self.user,
            title='Private File',
            file=self.test_audio,
            media_type='audio',
            file_size=2048,
            mime_type='audio/mpeg',
            is_public=False
        )
        
        response = self.client.get('/api/media/public_files/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)  # Should only see public file
        self.assertEqual(response.data[0]['title'], 'Public File')
    
    def test_filter_by_type(self):
        """Test filtering files by media type"""
        self.client.force_authenticate(user=self.user)
        
        # Create different types of files
        MediaFile.objects.create(
            user=self.user,
            title='Image File',
            file=self.test_image,
            media_type='image',
            file_size=1024,
            mime_type='image/jpeg'
        )
        
        MediaFile.objects.create(
            user=self.user,
            title='Audio File',
            file=self.test_audio,
            media_type='audio',
            file_size=2048,
            mime_type='audio/mpeg'
        )
        
        # Test image filter
        response = self.client.get('/api/media/by_type/?type=image')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['title'], 'Image File')
        
        # Test audio filter
        response = self.client.get('/api/media/by_type/?type=audio')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['title'], 'Audio File')
    
    def test_download_file(self):
        """Test downloading a file"""
        self.client.force_authenticate(user=self.user)
        
        media_file = MediaFile.objects.create(
            user=self.user,
            title='Test File',
            file=self.test_image,
            media_type='image',
            file_size=1024,
            mime_type='image/jpeg'
        )
        
        response = self.client.get(f'/api/media/{media_file.id}/download/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response['Content-Type'], 'image/jpeg')
    
    def test_download_unauthorized(self):
        """Test downloading a file without permission"""
        self.client.force_authenticate(user=self.user)
        
        # Create file owned by admin
        media_file = MediaFile.objects.create(
            user=self.admin_user,
            title='Admin File',
            file=self.test_image,
            media_type='image',
            file_size=1024,
            mime_type='image/jpeg',
            is_public=False
        )
        
        response = self.client.get(f'/api/media/{media_file.id}/download/')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
    
    def test_download_public_file(self):
        """Test downloading a public file by any user"""
        self.client.force_authenticate(user=self.user)
        
        # Create public file owned by admin
        media_file = MediaFile.objects.create(
            user=self.admin_user,
            title='Public File',
            file=self.test_image,
            media_type='image',
            file_size=1024,
            mime_type='image/jpeg',
            is_public=True
        )
        
        response = self.client.get(f'/api/media/{media_file.id}/download/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
    
    def test_delete_file(self):
        """Test deleting a file"""
        self.client.force_authenticate(user=self.user)
        
        media_file = MediaFile.objects.create(
            user=self.user,
            title='Test File',
            file=self.test_image,
            media_type='image',
            file_size=1024,
            mime_type='image/jpeg'
        )
        
        response = self.client.delete(f'/api/media/{media_file.id}/')
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        
        # Check that file is deleted
        self.assertFalse(MediaFile.objects.filter(id=media_file.id).exists())
    
    def test_delete_unauthorized(self):
        """Test deleting a file without permission"""
        self.client.force_authenticate(user=self.user)
        
        # Create file owned by admin
        media_file = MediaFile.objects.create(
            user=self.admin_user,
            title='Admin File',
            file=self.test_image,
            media_type='image',
            file_size=1024,
            mime_type='image/jpeg'
        )
        
        response = self.client.delete(f'/api/media/{media_file.id}/')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
    
    def test_access_logs(self):
        """Test that access logs are created"""
        self.client.force_authenticate(user=self.user)
        
        media_file = MediaFile.objects.create(
            user=self.user,
            title='Test File',
            file=self.test_image,
            media_type='image',
            file_size=1024,
            mime_type='image/jpeg'
        )
        
        # Download the file
        self.client.get(f'/api/media/{media_file.id}/download/')
        
        # Check that access log was created
        log = MediaAccessLog.objects.filter(media_file=media_file).first()
        self.assertIsNotNone(log)
        self.assertEqual(log.access_type, 'download')
        self.assertEqual(log.user, self.user)
    
    def test_invalid_file_type(self):
        """Test uploading invalid file type"""
        self.client.force_authenticate(user=self.user)
        
        invalid_file = SimpleUploadedFile(
            "test.txt",
            b"invalid content",
            content_type="text/plain"
        )
        
        data = {
            'file': invalid_file,
            'title': 'Invalid File',
        }
        
        response = self.client.post('/api/media/', data, format='multipart')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
    
    def tearDown(self):
        """Clean up test files"""
        # Clean up any created files
        for media_file in MediaFile.objects.all():
            if media_file.file and os.path.exists(media_file.file.path):
                os.remove(media_file.file.path)


class MediaAccessLogTestCase(APITestCase):
    def setUp(self):
        """Set up test data for access logs"""
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.admin_user = User.objects.create_superuser(
            username='admin',
            email='admin@example.com',
            password='admin123'
        )
        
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
    
    def test_admin_can_view_logs(self):
        """Test that admin users can view access logs"""
        self.client.force_authenticate(user=self.admin_user)
        
        # Create a media file and access log
        media_file = MediaFile.objects.create(
            user=self.user,
            title='Test File',
            file=self.test_image,
            media_type='image',
            file_size=1024,
            mime_type='image/jpeg'
        )
        
        MediaAccessLog.objects.create(
            media_file=media_file,
            user=self.user,
            ip_address='127.0.0.1',
            access_type='download'
        )
        
        response = self.client.get('/api/logs/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
    
    def test_regular_user_cannot_view_logs(self):
        """Test that regular users cannot view access logs"""
        self.client.force_authenticate(user=self.user)
        
        response = self.client.get('/api/logs/')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
    
    def test_logs_by_media_file(self):
        """Test getting logs for a specific media file"""
        self.client.force_authenticate(user=self.admin_user)
        
        media_file = MediaFile.objects.create(
            user=self.user,
            title='Test File',
            file=self.test_image,
            media_type='image',
            file_size=1024,
            mime_type='image/jpeg'
        )
        
        MediaAccessLog.objects.create(
            media_file=media_file,
            user=self.user,
            ip_address='127.0.0.1',
            access_type='download'
        )
        
        response = self.client.get(f'/api/logs/by_media_file/?media_file_id={media_file.id}')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
    
    def tearDown(self):
        """Clean up test files"""
        for media_file in MediaFile.objects.all():
            if media_file.file and os.path.exists(media_file.file.path):
                os.remove(media_file.file.path)
