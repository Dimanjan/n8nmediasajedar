from rest_framework import serializers
from .models import MediaFile, MediaAccessLog
from django.contrib.auth.models import User
import mimetypes
import os


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name']


class MediaFileSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    file_url = serializers.SerializerMethodField()
    file_size_mb = serializers.SerializerMethodField()
    
    class Meta:
        model = MediaFile
        fields = [
            'id', 'user', 'title', 'description', 'file', 'file_url',
            'media_type', 'file_size', 'file_size_mb', 'mime_type',
            'uploaded_at', 'updated_at', 'is_public'
        ]
        read_only_fields = ['id', 'user', 'file_size', 'mime_type', 'uploaded_at', 'updated_at']
    
    def get_file_url(self, obj):
        request = self.context.get('request')
        if request and obj.file:
            return request.build_absolute_uri(obj.file.url)
        return obj.get_file_url()
    
    def get_file_size_mb(self, obj):
        if obj.file_size:
            return round(obj.file_size / (1024 * 1024), 2)
        return 0
    
    def validate_file(self, value):
        """Validate file size and type"""
        if value:
            from django.conf import settings
            # Check file size
            if value.size > settings.MAX_FILE_SIZE:
                raise serializers.ValidationError(
                    f"File size must be no more than {settings.MAX_FILE_SIZE / (1024*1024)} MB"
                )
            
            # Check file extension
            file_extension = os.path.splitext(value.name)[1][1:].lower()
            allowed_extensions = (
                settings.ALLOWED_IMAGE_TYPES +
                settings.ALLOWED_AUDIO_TYPES +
                settings.ALLOWED_VIDEO_TYPES
            )
            
            if file_extension not in allowed_extensions:
                raise serializers.ValidationError(
                    f"File type '{file_extension}' is not allowed. Allowed types: {', '.join(allowed_extensions)}"
                )
        
        return value
    
    def create(self, validated_data):
        """Set user and determine media type and mime type"""
        from django.conf import settings
        request = self.context['request']
        validated_data['user'] = request.user
        
        # Determine media type based on file extension
        file_extension = os.path.splitext(validated_data['file'].name)[1][1:].lower()
        
        if file_extension in settings.ALLOWED_IMAGE_TYPES:
            validated_data['media_type'] = 'image'
        elif file_extension in settings.ALLOWED_AUDIO_TYPES:
            validated_data['media_type'] = 'audio'
        elif file_extension in settings.ALLOWED_VIDEO_TYPES:
            validated_data['media_type'] = 'video'
        else:
            validated_data['media_type'] = 'image'  # default
        
        # Set mime type
        validated_data['mime_type'] = mimetypes.guess_type(validated_data['file'].name)[0] or 'application/octet-stream'
        
        # Set file size
        validated_data['file_size'] = validated_data['file'].size
        
        return super().create(validated_data)


class MediaFileListSerializer(serializers.ModelSerializer):
    """Simplified serializer for list views"""
    user = serializers.StringRelatedField()
    file_url = serializers.SerializerMethodField()
    file_size_mb = serializers.SerializerMethodField()
    
    class Meta:
        model = MediaFile
        fields = [
            'id', 'user', 'title', 'media_type', 'file_size_mb',
            'uploaded_at', 'is_public', 'file_url'
        ]
    
    def get_file_url(self, obj):
        request = self.context.get('request')
        if request and obj.file:
            return request.build_absolute_uri(obj.file.url)
        return obj.get_file_url()
    
    def get_file_size_mb(self, obj):
        if obj.file_size:
            return round(obj.file_size / (1024 * 1024), 2)
        return 0


class MediaAccessLogSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    media_file = serializers.StringRelatedField()
    
    class Meta:
        model = MediaAccessLog
        fields = ['id', 'media_file', 'user', 'ip_address', 'user_agent', 'accessed_at', 'access_type']
        read_only_fields = ['id', 'accessed_at']


class MediaUploadSerializer(serializers.Serializer):
    """Serializer for file upload with additional metadata"""
    file = serializers.FileField()
    title = serializers.CharField(max_length=255)
    description = serializers.CharField(required=False, allow_blank=True)
    is_public = serializers.BooleanField(default=False)
    
    def validate_file(self, value):
        """Validate file size and type"""
        if value:
            from django.conf import settings
            # Check file size
            if value.size > settings.MAX_FILE_SIZE:
                raise serializers.ValidationError(
                    f"File size must be no more than {settings.MAX_FILE_SIZE / (1024*1024)} MB"
                )
            
            # Check file extension
            file_extension = os.path.splitext(value.name)[1][1:].lower()
            allowed_extensions = (
                settings.ALLOWED_IMAGE_TYPES +
                settings.ALLOWED_AUDIO_TYPES +
                settings.ALLOWED_VIDEO_TYPES
            )
            
            if file_extension not in allowed_extensions:
                raise serializers.ValidationError(
                    f"File type '{file_extension}' is not allowed. Allowed types: {', '.join(allowed_extensions)}"
                )
        
        return value 