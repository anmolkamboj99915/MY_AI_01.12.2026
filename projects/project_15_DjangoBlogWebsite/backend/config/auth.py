"""
Authentication configuration for the Django blog website.
Handles JWT token authentication and user management.
"""

from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.backends import ModelBackend
from django.db.models import Q
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.exceptions import InvalidToken, AuthenticationFailed
from rest_framework import exceptions
import jwt
from datetime import datetime, timedelta
from typing import Optional, Dict, Any

User = get_user_model()

class JWTAuthenticationBackend(ModelBackend):
    """
    Custom authentication backend that supports JWT tokens.
    """

    def authenticate(self, request, token: Optional[str] = None):
        """
        Authenticate user based on JWT token.
        """
        if token is None:
            auth_header = request.headers.get('Authorization')
            if auth_header and auth_header.startswith('Bearer '):
                token = auth_header.split(' ')[1]

        if token is None:
            return None

        try:
            payload = jwt.decode(
                token,
                settings.SECRET_KEY,
                algorithms=['HS256']
            )
            user_id = payload.get('user_id')
            if user_id:
                try:
                    user = User.objects.get(id=user_id)
                    return user if self.user_can_authenticate(user) else None
                except User.DoesNotExist:
                    return None
        except jwt.ExpiredSignatureError:
            raise AuthenticationFailed('Token has expired.')
        except jwt.InvalidTokenError:
            raise AuthenticationFailed('Invalid token.')

        return None

class CustomJWTAuthentication(JWTAuthentication):
    """
    Custom JWT authentication class with enhanced security.
    """

    def authenticate(self, request):
        """
        Authenticate request using JWT token.
        """
        try:
            return super().authenticate(request)
        except InvalidToken as e:
            raise exceptions.AuthenticationFailed(str(e))

    def get_raw_token(self, header):
        """
        Extract raw token from Authorization header.
        """
        parts = header.split()

        if len(parts) == 0:
            # Empty header
            return None
        if parts[0].lower() != 'bearer':
            # Assume the header does not contain a JWT
            return None
        if len(parts) != 2:
            raise AuthenticationFailed('Invalid token header. No credentials provided.')
        if len(parts) > 2:
            raise AuthenticationFailed('Invalid token header. Token string should not contain spaces.')

        return parts[1]

def create_jwt_token(user) -> Dict[str, str]:
    """
    Create JWT access and refresh tokens for a user.

    Args:
        user: Django user object

    Returns:
        Dictionary containing access and refresh tokens
    """
    refresh = RefreshToken.for_user(user)

    return {
        'refresh': str(refresh),
        'access': str(refresh.access_token),
    }

def validate_token(token: str) -> Dict[str, Any]:
    """
    Validate JWT token and return payload.

    Args:
        token: JWT token string

    Returns:
        Dictionary containing token payload

    Raises:
        AuthenticationFailed: If token is invalid or expired
    """
    try:
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=['HS256']
        )
        return payload
    except jwt.ExpiredSignatureError:
        raise AuthenticationFailed('Token has expired.')
    except jwt.InvalidTokenError:
        raise AuthenticationFailed('Invalid token.')

def generate_password_reset_token(user) -> str:
    """
    Generate a password reset token for a user.

    Args:
        user: Django user object

    Returns:
        Password reset token string
    """
    payload = {
        'user_id': user.id,
        'exp': datetime.utcnow() + timedelta(hours=1),
        'type': 'password_reset'
    }
    return jwt.encode(payload, settings.SECRET_KEY, algorithm='HS256')

def validate_password_reset_token(token: str) -> User:
    """
    Validate password reset token and return user.

    Args:
        token: Password reset token string

    Returns:
        User object

    Raises:
        AuthenticationFailed: If token is invalid or expired
    """
    try:
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=['HS256']
        )

        if payload.get('type') != 'password_reset':
            raise AuthenticationFailed('Invalid token type.')

        user_id = payload.get('user_id')
        if not user_id:
            raise AuthenticationFailed('Invalid token.')

        try:
            return User.objects.get(id=user_id)
        except User.DoesNotExist:
            raise AuthenticationFailed('User not found.')

    except jwt.ExpiredSignatureError:
        raise AuthenticationFailed('Token has expired.')
    except jwt.InvalidTokenError:
        raise AuthenticationFailed('Invalid token.')

class EmailAuthBackend(ModelBackend):
    """
    Authentication backend that allows authentication via email.
    """

    def authenticate(self, request, username=None, password=None, **kwargs):
        """
        Authenticate user using email and password.
        """
        try:
            user = User.objects.get(
                Q(email=username) | Q(username=username)
            )
            if user.check_password(password) and self.user_can_authenticate(user):
                return user
        except User.DoesNotExist:
            return None

        return None