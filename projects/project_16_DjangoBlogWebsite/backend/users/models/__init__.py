from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import MinLengthValidator

class User(AbstractUser):
    """
    Custom user model extending Django's AbstractUser.
    Includes additional fields and validation.
    """
    bio = models.TextField(
        max_length=500,
        blank=True,
        null=True,
        help_text="A short bio about yourself."
    )
    profile_picture = models.ImageField(
        upload_to='profile_pictures/',
        blank=True,
        null=True,
        help_text="Profile picture."
    )
    website = models.URLField(
        blank=True,
        null=True,
        help_text="Your personal website URL."
    )
    twitter_handle = models.CharField(
        max_length=15,
        blank=True,
        null=True,
        validators=[MinLengthValidator(4)],
        help_text="Your Twitter handle without the @ symbol."
    )

    class Meta:
        verbose_name = "User"
        verbose_name_plural = "Users"
        ordering = ['-date_joined']

    def __str__(self):
        return self.username

    def get_full_name(self):
        """
        Override to include first and last name.
        """
        full_name = super().get_full_name()
        return full_name.strip() if full_name else self.username

class UserSession(models.Model):
    """
    Model to track user sessions for security and analytics.
    """
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='sessions'
    )
    session_key = models.CharField(
        max_length=40,
        unique=True
    )
    ip_address = models.GenericIPAddressField()
    user_agent = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    last_activity = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        verbose_name = "User Session"
        verbose_name_plural = "User Sessions"
        ordering = ['-last_activity']

    def __str__(self):
        return f"{self.user.username} - {self.session_key[:8]}..."

class UserActivity(models.Model):
    """
    Model to track user activities for analytics and security.
    """
    ACTIVITY_TYPES = [
        ('login', 'Login'),
        ('logout', 'Logout'),
        ('create', 'Create'),
        ('update', 'Update'),
        ('delete', 'Delete'),
        ('view', 'View'),
    ]

    user = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='activities'
    )
    activity_type = models.CharField(
        max_length=10,
        choices=ACTIVITY_TYPES
    )
    target_model = models.CharField(
        max_length=50,
        blank=True,
        null=True
    )
    target_id = models.PositiveIntegerField(
        blank=True,
        null=True
    )
    metadata = models.JSONField(
        default=dict,
        blank=True
    )
    ip_address = models.GenericIPAddressField()
    user_agent = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "User Activity"
        verbose_name_plural = "User Activities"
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'activity_type']),
            models.Index(fields=['created_at']),
        ]

    def __str__(self):
        return f"{self.user.username if self.user else 'Anonymous'} - {self.activity_type}"

class UserToken(models.Model):
    """
    Model to store authentication tokens for users.
    """
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='tokens'
    )
    token = models.CharField(
        max_length=64,
        unique=True
    )
    token_type = models.CharField(
        max_length=20,
        default='api'
    )
    expires_at = models.DateTimeField()
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    last_used_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = "User Token"
        verbose_name_plural = "User Tokens"
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username} - {self.token_type} token"

    def is_expired(self):
        """
        Check if the token has expired.
        """
        from django.utils import timezone
        return timezone.now() > self.expires_at