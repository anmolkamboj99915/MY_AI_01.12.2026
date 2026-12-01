from django.http import JsonResponse
from django.conf import settings
from django.contrib.auth.models import AnonymousUser
import jwt
from jwt.exceptions import InvalidTokenError
from functools import wraps
from django.core.exceptions import PermissionDenied

class AuthMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # Skip authentication for OPTIONS requests (CORS preflight)
        if request.method == 'OPTIONS':
            return self.get_response(request)

        # Skip authentication for public endpoints
        if request.path in [
            '/api/auth/login/',
            '/api/auth/register/',
            '/api/posts/',
            '/api/posts/public/',
        ]:
            return self.get_response(request)

        # Extract token from Authorization header
        auth_header = request.headers.get('Authorization')
        if not auth_header or not auth_header.startswith('Bearer '):
            return JsonResponse(
                {'error': 'Authorization token is missing or invalid'},
                status=401
            )

        token = auth_header.split(' ')[1]

        try:
            # Decode and verify JWT token
            payload = jwt.decode(
                token,
                settings.SECRET_KEY,
                algorithms=['HS256']
            )
            user_id = payload.get('user_id')
            if user_id is None:
                raise PermissionDenied('Invalid token payload')

            # Attach user to request
            from django.contrib.auth import get_user_model
            User = get_user_model()
            try:
                user = User.objects.get(id=user_id)
                request.user = user
            except User.DoesNotExist:
                raise PermissionDenied('User not found')

        except InvalidTokenError:
            return JsonResponse(
                {'error': 'Invalid or expired token'},
                status=401
            )
        except PermissionDenied as e:
            return JsonResponse(
                {'error': str(e)},
                status=403
            )
        except Exception as e:
            return JsonResponse(
                {'error': 'Authentication failed'},
                status=500
            )

        response = self.get_response(request)
        return response

def token_required(view_func):
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        # Skip for OPTIONS requests
        if request.method == 'OPTIONS':
            return view_func(request, *args, **kwargs)

        # Skip for public endpoints
        if request.path in [
            '/api/auth/login/',
            '/api/auth/register/',
            '/api/posts/',
            '/api/posts/public/',
        ]:
            return view_func(request, *args, **kwargs)

        # Check for token in Authorization header
        auth_header = request.headers.get('Authorization')
        if not auth_header or not auth_header.startswith('Bearer '):
            return JsonResponse(
                {'error': 'Authorization token is missing or invalid'},
                status=401
            )

        token = auth_header.split(' ')[1]

        try:
            # Decode and verify JWT token
            payload = jwt.decode(
                token,
                settings.SECRET_KEY,
                algorithms=['HS256']
            )
            user_id = payload.get('user_id')
            if user_id is None:
                raise PermissionDenied('Invalid token payload')

            # Attach user to request
            from django.contrib.auth import get_user_model
            User = get_user_model()
            try:
                user = User.objects.get(id=user_id)
                request.user = user
            except User.DoesNotExist:
                raise PermissionDenied('User not found')

        except InvalidTokenError:
            return JsonResponse(
                {'error': 'Invalid or expired token'},
                status=401
            )
        except PermissionDenied as e:
            return JsonResponse(
                {'error': str(e)},
                status=403
            )
        except Exception as e:
            return JsonResponse(
                {'error': 'Authentication failed'},
                status=500
            )

        return view_func(request, *args, **kwargs)

    return _wrapped_view