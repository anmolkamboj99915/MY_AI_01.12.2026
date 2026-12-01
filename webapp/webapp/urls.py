"""
URL configuration for webapp project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
"""
from django.contrib import admin
from django.urls import path, include
from django.http import JsonResponse


def home(request):
    """Report that the web application is running."""
    return JsonResponse({"message": "AI system running"})

urlpatterns = [
    path('', home),
    path('admin/', admin.site.urls),

    # Generator API
    path("api/generate/", include("apps.generator.urls")),

    # Health API
    path("api/health/", include("apps.health.urls")),

    # Users API
    path("api/users/", include("apps.users.urls")),
]