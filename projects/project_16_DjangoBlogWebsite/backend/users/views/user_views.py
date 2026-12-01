from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.db import transaction
import json
from .models import UserProfile
from django.core.validators import validate_email
from django.core.exceptions import ObjectDoesNotExist

@csrf_exempt
@require_http_methods(["POST"])
def register_user(request):
    try:
        data = json.loads(request.body)
        username = data.get('username')
        email = data.get('email')
        password = data.get('password')

        if not all([username, email, password]):
            return JsonResponse({'error': 'Missing required fields'}, status=400)

        try:
            validate_email(email)
        except ValidationError:
            return JsonResponse({'error': 'Invalid email format'}, status=400)

        if len(password) < 8:
            return JsonResponse({'error': 'Password must be at least 8 characters'}, status=400)

        if UserProfile.objects.filter(username=username).exists():
            return JsonResponse({'error': 'Username already exists'}, status=400)

        if UserProfile.objects.filter(email=email).exists():
            return JsonResponse({'error': 'Email already exists'}, status=400)

        user = UserProfile.objects.create_user(
            username=username,
            email=email,
            password=password
        )

        return JsonResponse({
            'id': user.id,
            'username': user.username,
            'email': user.email
        }, status=201)

    except json.JSONDecodeError:
        return JsonResponse({'error': 'Invalid JSON data'}, status=400)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)

@csrf_exempt
@require_http_methods(["POST"])
def user_login(request):
    try:
        data = json.loads(request.body)
        username = data.get('username')
        password = data.get('password')

        if not all([username, password]):
            return JsonResponse({'error': 'Username and password are required'}, status=400)

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return JsonResponse({
                'id': user.id,
                'username': user.username,
                'email': user.email
            })
        else:
            return JsonResponse({'error': 'Invalid credentials'}, status=401)

    except json.JSONDecodeError:
        return JsonResponse({'error': 'Invalid JSON data'}, status=400)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)

@login_required
@require_http_methods(["POST"])
def user_logout(request):
    try:
        logout(request)
        return JsonResponse({'message': 'Successfully logged out'})
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)

@login_required
@require_http_methods(["GET"])
def get_user_profile(request):
    try:
        user = request.user
        profile = UserProfile.objects.get(id=user.id)

        return JsonResponse({
            'id': profile.id,
            'username': profile.username,
            'email': profile.email,
            'date_joined': profile.date_joined
        })
    except ObjectDoesNotExist:
        return JsonResponse({'error': 'User profile not found'}, status=404)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)

@login_required
@require_http_methods(["PUT"])
def update_user_profile(request):
    try:
        user = request.user
        data = json.loads(request.body)

        if 'email' in data:
            try:
                validate_email(data['email'])
            except ValidationError:
                return JsonResponse({'error': 'Invalid email format'}, status=400)

        if 'password' in data and len(data['password']) < 8:
            return JsonResponse({'error': 'Password must be at least 8 characters'}, status=400)

        with transaction.atomic():
            profile = UserProfile.objects.select_for_update().get(id=user.id)

            if 'username' in data:
                profile.username = data['username']
            if 'email' in data:
                profile.email = data['email']
            if 'password' in data:
                profile.set_password(data['password'])

            profile.save()

        return JsonResponse({
            'id': profile.id,
            'username': profile.username,
            'email': profile.email
        })
    except json.JSONDecodeError:
        return JsonResponse({'error': 'Invalid JSON data'}, status=400)
    except ObjectDoesNotExist:
        return JsonResponse({'error': 'User profile not found'}, status=404)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)

@login_required
@require_http_methods(["DELETE"])
def delete_user(request):
    try:
        user = request.user
        with transaction.atomic():
            user.delete()
        return JsonResponse({'message': 'User deleted successfully'})
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)