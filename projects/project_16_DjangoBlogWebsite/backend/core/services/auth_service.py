from django.contrib.auth import get_user_model
from django.contrib.auth.hashers import make_password
from django.core.exceptions import ValidationError
from django.db import transaction
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.exceptions import TokenError

User = get_user_model()

class AuthService:
    @staticmethod
    def validate_user_data(data):
        errors = {}

        if not data.get('username'):
            errors['username'] = 'This field is required.'
        if not data.get('email'):
            errors['email'] = 'This field is required.'
        elif not data.get('email').endswith('@example.com'):
            errors['email'] = 'Email must be from example.com domain.'

        if not data.get('password'):
            errors['password'] = 'This field is required.'
        elif len(data.get('password', '')) < 8:
            errors['password'] = 'Password must be at least 8 characters long.'

        if errors:
            raise ValidationError(errors)

    @staticmethod
    def create_user(data):
        AuthService.validate_user_data(data)

        if User.objects.filter(username=data['username']).exists():
            raise ValidationError({'username': 'Username already exists.'})

        if User.objects.filter(email=data['email']).exists():
            raise ValidationError({'email': 'Email already exists.'})

        user_data = {
            'username': data['username'],
            'email': data['email'],
            'password': make_password(data['password']),
        }

        try:
            with transaction.atomic():
                user = User.objects.create(**user_data)
                return user
        except Exception as e:
            raise ValidationError({'error': str(e)})

    @staticmethod
    def get_tokens_for_user(user):
        try:
            refresh = RefreshToken.for_user(user)
            return {
                'refresh': str(refresh),
                'access': str(refresh.access_token),
            }
        except TokenError as e:
            raise ValidationError({'error': str(e)})

    @staticmethod
    def authenticate_user(username, password):
        try:
            user = User.objects.get(username=username)
            if not user.check_password(password):
                raise ValidationError({'password': 'Incorrect password.'})
            return user
        except User.DoesNotExist:
            raise ValidationError({'username': 'User does not exist.'})

    @staticmethod
    def refresh_token(refresh_token):
        try:
            token = RefreshToken(refresh_token)
            return {
                'access': str(token.access_token),
            }
        except TokenError as e:
            raise ValidationError({'error': str(e)})

    @staticmethod
    def validate_token(token):
        try:
            RefreshToken(token)
            return True
        except TokenError:
            return False