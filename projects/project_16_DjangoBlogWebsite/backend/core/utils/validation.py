from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _

def validate_positive_integer(value):
    """
    Validate that the value is a positive integer.
    """
    if not isinstance(value, int) or value <= 0:
        raise ValidationError(
            _('%(value)s is not a positive integer'),
            params={'value': value},
        )

def validate_email_domain(value):
    """
    Validate that the email domain is from an allowed list.
    """
    allowed_domains = ['gmail.com', 'yahoo.com', 'outlook.com', 'example.com']
    if not any(value.endswith(f"@{domain}") for domain in allowed_domains):
        raise ValidationError(
            _('Email domain is not allowed. Allowed domains: %(domains)s'),
            params={'domains': ', '.join(allowed_domains)},
        )

def validate_slug(value):
    """
    Validate that the value is a valid slug (alphanumeric with hyphens and underscores).
    """
    import re
    if not re.match(r'^[a-zA-Z0-9_-]+$', value):
        raise ValidationError(
            _('%(value)s is not a valid slug. Only alphanumeric characters, hyphens, and underscores are allowed.'),
            params={'value': value},
        )

def validate_blog_title(value):
    """
    Validate that the blog title is not empty and is within length limits.
    """
    if not value or len(value.strip()) == 0:
        raise ValidationError(_('Blog title cannot be empty.'))
    if len(value) > 200:
        raise ValidationError(_('Blog title must be 200 characters or less.'))

def validate_blog_content(value):
    """
    Validate that the blog content is not empty and is within length limits.
    """
    if not value or len(value.strip()) == 0:
        raise ValidationError(_('Blog content cannot be empty.'))
    if len(value) > 10000:
        raise ValidationError(_('Blog content must be 10,000 characters or less.'))

def validate_username(value):
    """
    Validate that the username is valid (alphanumeric with underscores, 3-30 chars).
    """
    import re
    if not re.match(r'^[a-zA-Z0-9_]{3,30}$', value):
        raise ValidationError(
            _('Username must be 3-30 characters long and can only contain letters, numbers, and underscores.'),
        )

def validate_password(value):
    """
    Validate that the password meets complexity requirements.
    """
    if len(value) < 8:
        raise ValidationError(_('Password must be at least 8 characters long.'))
    if not any(char.isdigit() for char in value):
        raise ValidationError(_('Password must contain at least one digit.'))
    if not any(char.isupper() for char in value):
        raise ValidationError(_('Password must contain at least one uppercase letter.'))
    if not any(char.islower() for char in value):
        raise ValidationError(_('Password must contain at least one lowercase letter.'))

def validate_comment_content(value):
    """
    Validate that the comment content is not empty and is within length limits.
    """
    if not value or len(value.strip()) == 0:
        raise ValidationError(_('Comment content cannot be empty.'))
    if len(value) > 1000:
        raise ValidationError(_('Comment content must be 1,000 characters or less.'))

def validate_image_file_extension(value):
    """
    Validate that the uploaded file has an allowed image extension.
    """
    allowed_extensions = ['jpg', 'jpeg', 'png', 'gif', 'webp']
    if not value.name.split('.')[-1].lower() in allowed_extensions:
        raise ValidationError(
            _('Unsupported file extension. Allowed extensions: %(extensions)s'),
            params={'extensions': ', '.join(allowed_extensions)},
        )

def validate_image_file_size(value):
    """
    Validate that the uploaded image file size is within limits.
    """
    max_size = 5 * 1024 * 1024  # 5MB
    if value.size > max_size:
        raise ValidationError(
            _('Image file size must be less than %(size)s MB.'),
            params={'size': max_size / (1024 * 1024)},
        )

def validate_date_not_in_future(value):
    """
    Validate that the date is not in the future.
    """
    from datetime import date
    if value > date.today():
        raise ValidationError(_('Date cannot be in the future.'))

def validate_date_not_in_past(value):
    """
    Validate that the date is not in the past.
    """
    from datetime import date
    if value < date.today():
        raise ValidationError(_('Date cannot be in the past.'))