from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils.translation import gettext_lazy as _

User = get_user_model()

class UserService:
    @staticmethod
    def create_user(email, password, **extra_fields):
        """
        Create and save a User with the given email and password.
        """
        if not email:
            raise ValidationError(_('The Email must be set'))
        email = UserManager.normalize_email(email)
        user = User(email=email, **extra_fields)
        user.set_password(password)
        user.full_clean()
        user.save()
        return user

    @staticmethod
    def update_user(user_id, **update_fields):
        """
        Update user information.
        """
        try:
            user = User.objects.get(pk=user_id)
        except User.DoesNotExist:
            raise ValidationError(_('User does not exist'))

        for field, value in update_fields.items():
            setattr(user, field, value)

        user.full_clean()
        user.save()
        return user

    @staticmethod
    @transaction.atomic
    def delete_user(user_id):
        """
        Delete a user by ID.
        """
        try:
            user = User.objects.get(pk=user_id)
        except User.DoesNotExist:
            raise ValidationError(_('User does not exist'))

        user.delete()
        return True

    @staticmethod
    def get_user_by_email(email):
        """
        Retrieve a user by email.
        """
        try:
            return User.objects.get(email=email)
        except User.DoesNotExist:
            return None

    @staticmethod
    def get_user_by_id(user_id):
        """
        Retrieve a user by ID.
        """
        try:
            return User.objects.get(pk=user_id)
        except User.DoesNotExist:
            return None

    @staticmethod
    def list_users():
        """
        List all users.
        """
        return User.objects.all()

class UserManager:
    @staticmethod
    def normalize_email(email):
        """
        Normalize the email address by lowercasing the domain part of it.
        """
        email = email or ''
        try:
            email_name, domain_part = email.strip().rsplit('@', 1)
        except ValueError:
            pass
        else:
            email = '@'.join([email_name, domain_part.lower()])
        return email