from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'media', views.MediaFileViewSet, basename='media')
router.register(r'logs', views.MediaAccessLogViewSet, basename='logs')

urlpatterns = [
    path('api/', include(router.urls)),
] 