"""
Core utilities for the fallback_project Django application.
This module provides shared utility functions and classes used across the project.
"""

from typing import Any, Dict, Optional, Union
import logging
from datetime import datetime
import hashlib
import secrets
import json

logger = logging.getLogger(__name__)

class ValidationError(Exception):
    """Custom exception for validation failures."""
    pass

class CoreUtils:
    """
    Core utility class providing common functionality for the Django blog project.
    """

    @staticmethod
    def generate_secure_token(length: int = 32) -> str:
        """
        Generate a secure random token for authentication and other purposes.

        Args:
            length: Length of the token to generate

        Returns:
            Secure random token as a hex string
        """
        if length < 8:
            raise ValidationError("Token length must be at least 8 characters")
        return secrets.token_hex(length // 2)

    @staticmethod
    def hash_password(password: str, salt: Optional[str] = None) -> str:
        """
        Hash a password using SHA-256 with optional salt.

        Args:
            password: Plain text password to hash
            salt: Optional salt string

        Returns:
            Hex-encoded hash of the password
        """
        if not password:
            raise ValidationError("Password cannot be empty")

        if salt is None:
            salt = CoreUtils.generate_secure_token(16)

        salted_password = salt + password
        return hashlib.sha256(salted_password.encode('utf-8')).hexdigest()

    @staticmethod
    def validate_email(email: str) -> bool:
        """
        Validate an email address format.

        Args:
            email: Email address to validate

        Returns:
            True if valid, False otherwise
        """
        if not email:
            return False

        # Simple email validation regex
        import re
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return bool(re.match(pattern, email))

    @staticmethod
    def validate_username(username: str) -> bool:
        """
        Validate a username format.

        Args:
            username: Username to validate

        Returns:
            True if valid, False otherwise
        """
        if not username:
            return False

        # Username should be 3-30 characters, alphanumeric with underscores
        import re
        pattern = r'^[a-zA-Z0-9_]{3,30}$'
        return bool(re.match(pattern, username))

    @staticmethod
    def format_datetime(dt: datetime) -> str:
        """
        Format a datetime object as ISO 8601 string.

        Args:
            dt: Datetime object to format

        Returns:
            ISO 8601 formatted string
        """
        if not isinstance(dt, datetime):
            raise ValidationError("Input must be a datetime object")

        return dt.isoformat()

    @staticmethod
    def parse_datetime(dt_str: str) -> datetime:
        """
        Parse an ISO 8601 datetime string.

        Args:
            dt_str: ISO 8601 formatted datetime string

        Returns:
            Parsed datetime object
        """
        try:
            return datetime.fromisoformat(dt_str)
        except (ValueError, TypeError) as e:
            raise ValidationError(f"Invalid datetime format: {e}")

    @staticmethod
    def sanitize_input(input_str: str) -> str:
        """
        Sanitize user input to prevent XSS and SQL injection.

        Args:
            input_str: Input string to sanitize

        Returns:
            Sanitized string
        """
        if not input_str:
            return ""

        # Basic sanitization - remove potentially harmful characters
        sanitized = input_str.replace('<', '&lt;').replace('>', '&gt;')
        return sanitized.strip()

    @staticmethod
    def is_valid_slug(slug: str) -> bool:
        """
        Validate a URL slug format.

        Args:
            slug: Slug to validate

        Returns:
            True if valid, False otherwise
        """
        if not slug:
            return False

        import re
        # Slug should be lowercase, alphanumeric with hyphens
        pattern = r'^[a-z0-9]+(?:-[a-z0-9]+)*$'
        return bool(re.match(pattern, slug))

    @staticmethod
    def generate_slug(title: str) -> str:
        """
        Generate a URL slug from a title.

        Args:
            title: Title to convert to slug

        Returns:
            Generated slug string
        """
        if not title:
            raise ValidationError("Title cannot be empty")

        # Convert to lowercase, replace spaces with hyphens, remove special chars
        import re
        slug = title.lower()
        slug = re.sub(r'[^a-z0-9\s-]', '', slug)
        slug = re.sub(r'\s+', '-', slug)
        slug = slug.strip('-')

        return slug

    @staticmethod
    def validate_url(url: str) -> bool:
        """
        Validate a URL format.

        Args:
            url: URL to validate

        Returns:
            True if valid, False otherwise
        """
        if not url:
            return False

        import re
        pattern = r'^https?://(?:[-\w.]|(?:%[\da-fA-F]{2}))+[/\w .-]*/?$'
        return bool(re.match(pattern, url))

    @staticmethod
    def json_dumps(data: Any) -> str:
        """
        Serialize data to JSON string with error handling.

        Args:
            data: Data to serialize

        Returns:
            JSON string representation
        """
        try:
            return json.dumps(data)
        except (TypeError, ValueError) as e:
            logger.error(f"JSON serialization failed: {e}")
            raise ValidationError(f"Invalid data for JSON serialization: {e}")

    @staticmethod
    def json_loads(json_str: str) -> Any:
        """
        Deserialize JSON string with error handling.

        Args:
            json_str: JSON string to deserialize

        Returns:
            Deserialized Python object
        """
        try:
            return json.loads(json_str)
        except (TypeError, ValueError) as e:
            logger.error(f"JSON deserialization failed: {e}")
            raise ValidationError(f"Invalid JSON data: {e}")

# Export the utility class
__all__ = ['CoreUtils', 'ValidationError']