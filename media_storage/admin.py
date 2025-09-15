from django.contrib import admin
from .models import MediaFile, MediaAccessLog


@admin.register(MediaFile)
class MediaFileAdmin(admin.ModelAdmin):
    list_display = ['id', 'title', 'user', 'media_type', 'file_size_mb', 'uploaded_at', 'is_public']
    list_filter = ['media_type', 'is_public', 'uploaded_at', 'user']
    search_fields = ['title', 'description', 'user__username']
    readonly_fields = ['id', 'uploaded_at', 'updated_at', 'file_size', 'mime_type']
    list_per_page = 20
    
    def file_size_mb(self, obj):
        if obj.file_size:
            return f"{obj.file_size / (1024 * 1024):.2f} MB"
        return "0 MB"
    file_size_mb.short_description = 'File Size (MB)'
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('user')


@admin.register(MediaAccessLog)
class MediaAccessLogAdmin(admin.ModelAdmin):
    list_display = ['id', 'media_file', 'user', 'ip_address', 'access_type', 'accessed_at']
    list_filter = ['access_type', 'accessed_at', 'user']
    search_fields = ['media_file__title', 'user__username', 'ip_address']
    readonly_fields = ['id', 'accessed_at']
    list_per_page = 50
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('media_file', 'user')
