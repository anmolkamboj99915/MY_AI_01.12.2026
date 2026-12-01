"""
Utility functions and helpers for the blog application.
"""

from django.core.exceptions import ValidationError
from django.utils.text import slugify
from django.utils import timezone
import re

def validate_slug(value):
    """
    Validate that the slug contains only valid characters.
    """
    if not re.match(r'^[a-zA-Z0-9-]+$', value):
        raise ValidationError(
            'Slug can only contain letters, numbers, and hyphens.'
        )

def generate_slug(title, queryset=None):
    """
    Generate a unique slug from a title.
    If queryset is provided, ensure the slug is unique within that queryset.
    """
    slug = slugify(title)[:50]

    if queryset is not None:
        original_slug = slug
        counter = 1
        while queryset.filter(slug=slug).exists():
            slug = f"{original_slug}-{counter}"
            counter += 1

    return slug

def get_current_time():
    """
    Return the current timezone-aware datetime.
    """
    return timezone.now()

def clean_html(html_string):
    """
    Basic HTML cleaning to prevent XSS attacks.
    """
    if not html_string:
        return ""

    # Remove script tags
    cleaned = re.sub(r'<script.*?>.*?</script>', '', html_string, flags=re.DOTALL|re.IGNORECASE)
    # Remove event handlers
    cleaned = re.sub(r'on\w+\s*=', '', cleaned, flags=re.IGNORECASE)
    # Remove javascript: URLs
    cleaned = re.sub(r'href\s*=\s*["\']\s*javascript:', 'href="', cleaned, flags=re.IGNORECASE)

    return cleaned.strip()

def truncate_words(text, num_words=50):
    """
    Truncate text to a certain number of words.
    """
    words = text.split()
    if len(words) > num_words:
        return ' '.join(words[:num_words]) + '...'
    return text