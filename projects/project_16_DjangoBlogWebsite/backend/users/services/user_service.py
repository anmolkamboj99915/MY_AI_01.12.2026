from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.db import transaction
from typing import Optional, Dict, Any

User = get_user_model()

class UserService:
    """
    Service layer for user operations.
    Handles business logic for user creation, retrieval, updating, and deletion.
    """

    @classmethod
    def create_user(cls, data: Dict[str, Any]) -> User:
        """
        Create a new user with validated data.

        Args:
            data: Dictionary containing user data (email, username, password, etc.)

        Returns:
            Created User instance

        Raises:
            ValidationError: If data is invalid or user already exists
        """
        required_fields = ['email', 'username', 'password']
        for field in required_fields:
            if field not in data:
                raise ValidationError(f"Missing required field: {field}")

        if User.objects.filter(email=data['email']).exists():
            raise ValidationError("User with this email already exists.")

        if User.objects.filter(username=data['username']).exists():
            raise ValidationError("User with this username already exists.")

        try:
            user = User.objects.create_user(
                email=data['email'],
                username=data['username'],
                password=data['password'],
            )

            # Set additional fields if provided
            if 'first_name' in data:
                user.first_name = data['first_name']
            if 'last_name' in data:
                user.last_name = data['last_name']

            user.full_clean()
            user.save()

            return user
        except Exception as e:
            raise ValidationError(f"Failed to create user: {str(e)}")

    @classmethod
    def get_user_by_id(cls, user_id: int) -> Optional[User]:
        """
        Retrieve a user by their ID.

        Args:
            user_id: ID of the user to retrieve

        Returns:
            User instance if found, None otherwise
        """
        try:
            return User.objects.get(id=user_id)
        except User.DoesNotExist:
            return None

    @classmethod
    def get_user_by_email(cls, email: str) -> Optional[User]:
        """
        Retrieve a user by their email address.

        Args:
            email: Email address of the user to retrieve

        Returns:
            User instance if found, None otherwise
        """
        try:
            return User.objects.get(email=email)
        except User.DoesNotExist:
            return None

    @classmethod
    def get_user_by_username(cls, username: str) -> Optional[User]:
        """
        Retrieve a user by their username.

        Args:
            username: Username of the user to retrieve

        Returns:
            User instance if found, None otherwise
        """
        try:
            return User.objects.get(username=username)
        except User.DoesNotExist:
            return None

    @classmethod
    @transaction.atomic
    def update_user(cls, user_id: int, data: Dict[str, Any]) -> User:
        """
        Update an existing user with validated data.

        Args:
            user_id: ID of the user to update
            data: Dictionary containing fields to update

        Returns:
            Updated User instance

        Raises:
            ValidationError: If user doesn't exist or data is invalid
        """
        user = cls.get_user_by_id(user_id)
        if not user:
            raise ValidationError("User not found.")

        if 'email' in data and data['email'] != user.email:
            if User.objects.filter(email=data['email']).exists():
                raise ValidationError("User with this email already exists.")
            user.email = data['email']

        if 'username' in data and data['username'] != user.username:
            if User.objects.filter(username=data['username']).exists():
                raise ValidationError("User with this username already exists.")
            user.username = data['username']

        if 'password' in data:
            user.set_password(data['password'])

        for field in ['first_name', 'last_name']:
            if field in data:
                setattr(user, field, data[field])

        try:
            user.full_clean()
            user.save()
            return user
        except Exception as e:
            raise ValidationError(f"Failed to update user: {str(e)}")

    @classmethod
    @transaction.atomic
    def delete_user(cls, user_id: int) -> bool:
        """
        Delete a user by their ID.

        Args:
            user_id: ID of the user to delete

        Returns:
            True if deletion was successful, False otherwise

        Raises:
            ValidationError: If user doesn't exist
        """
        user = cls.get_user_by_id(user_id)
        if not user:
            raise ValidationError("User not found.")

        try:
            user.delete()
            return True
        except Exception as e:
            raise ValidationError(f"Failed to delete user: {str(e)}")

    @classmethod
    def authenticate_user(cls, username: str, password: str) -> Optional[User]:
        """
        Authenticate a user with username and password.

        Args:
            username: Username of the user
            password: Password to verify

        Returns:
            Authenticated User instance if successful, None otherwise
        """
        try:
            user = User.objects.get(username=username)
            if user.check_password(password):
                return user
            return None
        except User.DoesNotExist:
            return None

    @classmethod
    def list_users(cls, limit: int = 100, offset: int = 0) -> list[User]:
        """
        List users with pagination.

        Args:
            limit: Maximum number of users to return
            offset: Number of users to skip

        Returns:
            List of User instances
        """
        return list(User.objects.all().order_by('id')[offset:offset + limit])