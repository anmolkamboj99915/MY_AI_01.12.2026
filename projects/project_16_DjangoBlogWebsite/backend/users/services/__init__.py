"""
Users services module for the fallback_project Django application.
Provides user management, authentication, and authorization services.
"""

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.db.models import Q

User = get_user_model()

def create_user(email, password, **extra_fields):
    """
    Create and save a new user with the given email and password.

    Args:
        email (str): User's email address
        password (str): User's password
        **extra_fields: Additional fields for the user model

    Returns:
        User: The newly created user instance

    Raises:
        ValidationError: If the email is already in use or validation fails
    """
    if User.objects.filter(email=email).exists():
        raise ValidationError(f"User with email {email} already exists.")

    user = User(email=email, **extra_fields)
    user.set_password(password)
    user.full_clean()
    user.save()

    return user

def update_user(user_id, **update_fields):
    """
    Update an existing user with the provided fields.

    Args:
        user_id (int): ID of the user to update
        **update_fields: Fields to update on the user

    Returns:
        User: The updated user instance

    Raises:
        ValidationError: If the user doesn't exist or validation fails
    """
    try:
        user = User.objects.get(pk=user_id)
    except User.DoesNotExist:
        raise ValidationError(f"User with id {user_id} does not exist.")

    for field, value in update_fields.items():
        setattr(user, field, value)

    user.full_clean()
    user.save()

    return user

def get_user_by_email(email):
    """
    Retrieve a user by their email address.

    Args:
        email (str): User's email address

    Returns:
        User: The user instance if found, None otherwise
    """
    try:
        return User.objects.get(email=email)
    except User.DoesNotExist:
        return None

def get_user_by_id(user_id):
    """
    Retrieve a user by their ID.

    Args:
        user_id (int): User's ID

    Returns:
        User: The user instance if found, None otherwise
    """
    try:
        return User.objects.get(pk=user_id)
    except User.DoesNotExist:
        return None

def delete_user(user_id):
    """
    Delete a user by their ID.

    Args:
        user_id (int): ID of the user to delete

    Returns:
        bool: True if deletion was successful, False otherwise

    Raises:
        ValidationError: If the user doesn't exist
    """
    try:
        user = User.objects.get(pk=user_id)
        user.delete()
        return True
    except User.DoesNotExist:
        raise ValidationError(f"User with id {user_id} does not exist.")

def search_users(query):
    """
    Search for users based on a query string.

    Args:
        query (str): Search string to match against email addresses

    Returns:
        QuerySet: A queryset of matching users
    """
    return User.objects.filter(
        Q(email__icontains=query) |
        Q(first_name__icontains=query) |
        Q(last_name__icontains=query)
    )

def authenticate_user(email, password):
    """
    Authenticate a user with email and password.

    Args:
        email (str): User's email address
        password (str): User's password

    Returns:
        User: The authenticated user instance if successful, None otherwise
    """
    try:
        user = User.objects.get(email=email)
        if user.check_password(password):
            return user
        return None
    except User.DoesNotExist:
        return None