"""
Middleware initialization for the Django blog website.
This module sets up authentication and security middleware.
"""

from django.conf import settings
from django.utils.deprecation import MiddlewareNotUsed

if not settings.DEBUG:
    raise MiddlewareNotUsed("Middleware is only enabled in DEBUG mode")

class AuthenticationMiddleware:
    """
    Middleware for handling authentication and token validation.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # Authentication logic would go here
        response = self.get_response(request)
        return response

class SecurityHeadersMiddleware:
    """
    Middleware for adding security headers to responses.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        response['X-Content-Type-Options'] = 'nosniff'
        response['X-Frame-Options'] = 'DENY'
        response['X-XSS-Protection'] = '1; mode=block'
        return response

class RequestValidationMiddleware:
    """
    Middleware for validating incoming requests.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # Basic request validation
        if request.method not in ['GET', 'POST', 'PUT', 'DELETE']:
            return HttpResponseBadRequest("Invalid HTTP method")

        response = self.get_response(request)
        return response

# Default Django middleware
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
    'backend.config.middleware.AuthenticationMiddleware',
    'backend.config.middleware.SecurityHeadersMiddleware',
    'backend.config.middleware.RequestValidationMiddleware',
]