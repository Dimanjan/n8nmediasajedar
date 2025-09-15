from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser, FormParser
from django.shortcuts import get_object_or_404
from django.http import HttpResponse, Http404
from django.conf import settings
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
import os
import mimetypes

from .models import MediaFile, MediaAccessLog
from .serializers import (
    MediaFileSerializer, MediaFileListSerializer, 
    MediaAccessLogSerializer, MediaUploadSerializer
)


class IsOwnerOrReadOnly(permissions.BasePermission):
    """
    Custom permission to only allow owners of an object to edit it.
    """
    def has_object_permission(self, request, view, obj):
        # Read permissions are allowed for any request,
        # so we'll always allow GET, HEAD or OPTIONS requests.
        if request.method in permissions.SAFE_METHODS:
            return True

        # Write permissions are only allowed to the owner of the media file.
        return obj.user == request.user


class MediaFileViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing media files.
    Provides CRUD operations for media files with proper permissions.
    """
    parser_classes = (MultiPartParser, FormParser)
    permission_classes = [permissions.IsAuthenticated, IsOwnerOrReadOnly]
    
    def get_queryset(self):
        """Filter queryset based on user and public files"""
        user = self.request.user
        
        # If user is staff, show all files
        if user.is_staff:
            return MediaFile.objects.all()
        
        # Show user's own files and public files
        from django.db import models
        return MediaFile.objects.filter(
            models.Q(user=user) | models.Q(is_public=True)
        )
    
    def get_object(self):
        """Override to handle permission checking for individual objects"""
        # For individual object access, we need to check all files
        # to properly handle permission denied vs not found
        try:
            obj = MediaFile.objects.get(pk=self.kwargs['pk'])
            user = self.request.user
            
            # Staff can access all files
            if user.is_staff:
                return obj
            
            # Users can access their own files or public files
            if obj.user == user or obj.is_public:
                return obj
            
            # For other cases, raise permission denied
            from django.core.exceptions import PermissionDenied
            raise PermissionDenied("You don't have permission to access this file.")
        except MediaFile.DoesNotExist:
            from django.core.exceptions import PermissionDenied
            raise PermissionDenied("You don't have permission to access this file.")
    
    def get_serializer_class(self):
        """Use different serializers for different actions"""
        if self.action == 'list':
            return MediaFileListSerializer
        return MediaFileSerializer
    
    def perform_create(self, serializer):
        """Set the user when creating a media file"""
        serializer.save(user=self.request.user)
        
        # Log the upload
        MediaAccessLog.objects.create(
            media_file=serializer.instance,
            user=self.request.user,
            ip_address=self.get_client_ip(),
            user_agent=self.request.META.get('HTTP_USER_AGENT', ''),
            access_type='upload'
        )
    
    def perform_update(self, serializer):
        """Update the media file"""
        serializer.save()
    
    def perform_destroy(self, instance):
        """Delete the media file and log the action"""
        # Log the deletion
        MediaAccessLog.objects.create(
            media_file=instance,
            user=self.request.user,
            ip_address=self.get_client_ip(),
            user_agent=self.request.META.get('HTTP_USER_AGENT', ''),
            access_type='delete'
        )
        instance.delete()
    
    def get_client_ip(self):
        """Get client IP address"""
        x_forwarded_for = self.request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = self.request.META.get('REMOTE_ADDR')
        return ip
    
    @action(detail=True, methods=['get'])
    def download(self, request, pk=None):
        """Download a media file"""
        media_file = self.get_object()
        
        # Check if user has permission to download
        if not media_file.is_public and media_file.user != request.user:
            raise PermissionDenied("You don't have permission to download this file.")
        
        # Log the download
        MediaAccessLog.objects.create(
            media_file=media_file,
            user=request.user,
            ip_address=self.get_client_ip(),
            user_agent=request.META.get('HTTP_USER_AGENT', ''),
            access_type='download'
        )
        
        # Return file response
        if media_file.file and os.path.exists(media_file.file.path):
            with open(media_file.file.path, 'rb') as f:
                response = HttpResponse(f.read(), content_type=media_file.mime_type)
                response['Content-Disposition'] = f'attachment; filename="{os.path.basename(media_file.file.name)}"'
                return response
        else:
            raise Http404("File not found")
    
    @action(detail=True, methods=['get'])
    def stream(self, request, pk=None):
        """Stream a media file (for audio/video)"""
        media_file = self.get_object()
        
        # Check if user has permission to stream
        if not media_file.is_public and media_file.user != request.user:
            raise PermissionDenied("You don't have permission to stream this file.")
        
        # Log the view
        MediaAccessLog.objects.create(
            media_file=media_file,
            user=request.user,
            ip_address=self.get_client_ip(),
            user_agent=request.META.get('HTTP_USER_AGENT', ''),
            access_type='view'
        )
        
        # Return file response for streaming
        if media_file.file and os.path.exists(media_file.file.path):
            response = HttpResponse(content_type=media_file.mime_type)
            response['Content-Disposition'] = f'inline; filename="{os.path.basename(media_file.file.name)}"'
            response['X-Accel-Buffering'] = 'no'  # Disable buffering for streaming
            return response
        else:
            raise Http404("File not found")
    
    @action(detail=False, methods=['post'])
    def upload(self, request):
        """Upload a new media file"""
        serializer = MediaUploadSerializer(data=request.data, context={'request': request})
        
        if serializer.is_valid():
            # Create the media file
            media_file_data = {
                'file': serializer.validated_data['file'],
                'title': serializer.validated_data['title'],
                'description': serializer.validated_data.get('description', ''),
                'is_public': serializer.validated_data.get('is_public', False),
            }
            
            media_serializer = MediaFileSerializer(data=media_file_data, context={'request': request})
            if media_serializer.is_valid():
                media_file = media_serializer.save(user=request.user)
                
                # Log the upload
                MediaAccessLog.objects.create(
                    media_file=media_file,
                    user=request.user,
                    ip_address=self.get_client_ip(),
                    user_agent=request.META.get('HTTP_USER_AGENT', ''),
                    access_type='upload'
                )
                
                return Response(media_serializer.data, status=status.HTTP_201_CREATED)
            else:
                return Response(media_serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=False, methods=['get'])
    def my_files(self, request):
        """Get current user's files"""
        queryset = MediaFile.objects.filter(user=request.user)
        serializer = MediaFileListSerializer(queryset, many=True, context={'request': request})
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def public_files(self, request):
        """Get public files"""
        queryset = MediaFile.objects.filter(is_public=True)
        serializer = MediaFileListSerializer(queryset, many=True, context={'request': request})
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def by_type(self, request):
        """Get files filtered by media type"""
        media_type = request.query_params.get('type', '')
        if media_type not in ['image', 'audio', 'video']:
            return Response(
                {'error': 'Invalid media type. Use: image, audio, or video'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        queryset = self.get_queryset().filter(media_type=media_type)
        serializer = MediaFileListSerializer(queryset, many=True, context={'request': request})
        return Response(serializer.data)


class MediaAccessLogViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for viewing media access logs (read-only).
    Only staff users can access logs.
    """
    serializer_class = MediaAccessLogSerializer
    permission_classes = [permissions.IsAdminUser]
    
    def get_queryset(self):
        """Filter logs based on user permissions"""
        user = self.request.user
        
        if user.is_superuser:
            return MediaAccessLog.objects.all()
        elif user.is_staff:
            return MediaAccessLog.objects.filter(media_file__user=user)
        else:
            return MediaAccessLog.objects.none()
    
    @action(detail=False, methods=['get'])
    def by_media_file(self, request):
        """Get logs for a specific media file"""
        media_file_id = request.query_params.get('media_file_id')
        if not media_file_id:
            return Response(
                {'error': 'media_file_id parameter is required'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            media_file = MediaFile.objects.get(id=media_file_id)
            # Check if user has permission to view this file's logs
            if not request.user.is_staff and media_file.user != request.user:
                raise PermissionDenied("You don't have permission to view these logs.")
            
            logs = MediaAccessLog.objects.filter(media_file=media_file)
            serializer = self.get_serializer(logs, many=True)
            return Response(serializer.data)
        except MediaFile.DoesNotExist:
            return Response(
                {'error': 'Media file not found'}, 
                status=status.HTTP_404_NOT_FOUND
            )
