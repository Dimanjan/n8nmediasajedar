from django.db import models
from django.contrib.auth.models import User
from django.core.validators import FileExtensionValidator
from django.conf import settings
import os
import uuid


def get_upload_path(instance, filename):
    """Generate upload path based on media type"""
    ext = filename.split('.')[-1]
    filename = f"{uuid.uuid4()}.{ext}"
    
    if instance.media_type == 'image':
        return os.path.join('images', filename)
    elif instance.media_type == 'audio':
        return os.path.join('audio', filename)
    elif instance.media_type == 'video':
        return os.path.join('videos', filename)
    else:
        return os.path.join('others', filename)


class MediaFile(models.Model):
    MEDIA_TYPES = [
        ('image', 'Image'),
        ('audio', 'Audio'),
        ('video', 'Video'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='media_files')
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)
    file = models.FileField(
        upload_to=get_upload_path,
        validators=[
            FileExtensionValidator(
                allowed_extensions=(
                    settings.ALLOWED_IMAGE_TYPES + 
                    settings.ALLOWED_AUDIO_TYPES + 
                    settings.ALLOWED_VIDEO_TYPES
                )
            )
        ]
    )
    media_type = models.CharField(max_length=10, choices=MEDIA_TYPES, default='image')
    file_size = models.BigIntegerField(null=True, blank=True)
    mime_type = models.CharField(max_length=100, null=True, blank=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_public = models.BooleanField(default=False)
    
    class Meta:
        ordering = ['-uploaded_at']
        indexes = [
            models.Index(fields=['user', 'media_type']),
            models.Index(fields=['uploaded_at']),
            models.Index(fields=['is_public']),
        ]
    
    def __str__(self):
        return f"{self.title} ({self.media_type})"
    
    def save(self, *args, **kwargs):
        if not self.file_size and self.file:
            self.file_size = self.file.size
        super().save(*args, **kwargs)
    
    def get_file_url(self):
        """Get the URL for the file"""
        if self.file:
            return self.file.url
        return None
    
    def get_file_path(self):
        """Get the absolute file path"""
        if self.file:
            return self.file.path
        return None
    
    def delete(self, *args, **kwargs):
        # Delete the actual file when the model is deleted
        if self.file:
            if os.path.isfile(self.file.path):
                os.remove(self.file.path)
        super().delete(*args, **kwargs)


class MediaAccessLog(models.Model):
    """Log for tracking file access"""
    media_file = models.ForeignKey(MediaFile, on_delete=models.CASCADE, related_name='access_logs')
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    ip_address = models.GenericIPAddressField()
    user_agent = models.TextField(blank=True, null=True)
    accessed_at = models.DateTimeField(auto_now_add=True)
    access_type = models.CharField(max_length=20, choices=[
        ('download', 'Download'),
        ('view', 'View'),
        ('upload', 'Upload'),
    ])
    
    class Meta:
        ordering = ['-accessed_at']
        indexes = [
            models.Index(fields=['media_file', 'accessed_at']),
            models.Index(fields=['user', 'accessed_at']),
        ]
    
    def __str__(self):
        return f"{self.media_file.title} - {self.access_type} at {self.accessed_at}"
