from django.db import models
from django.core.validators import MinLengthValidator
from django.utils import timezone
from django.contrib.auth import get_user_model

User = get_user_model()

class Comment(models.Model):
    """
    Model representing a comment on a blog post.
    """
    post = models.ForeignKey(
        'blog.Post',
        on_delete=models.CASCADE,
        related_name='comments',
        verbose_name='Blog Post'
    )
    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='comments',
        verbose_name='Author'
    )
    content = models.TextField(
        validators=[MinLengthValidator(10, message="Comment must be at least 10 characters long.")],
        verbose_name='Comment Content'
    )
    created_at = models.DateTimeField(
        default=timezone.now,
        verbose_name='Creation Time'
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name='Last Update Time'
    )
    is_active = models.BooleanField(
        default=True,
        verbose_name='Is Active'
    )

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Comment'
        verbose_name_plural = 'Comments'

    def __str__(self):
        return f"Comment by {self.author.username} on {self.post.title}"

    def save(self, *args, **kwargs):
        if not self.content.strip():
            raise ValueError("Comment content cannot be empty.")
        super().save(*args, **kwargs)

    def deactivate(self):
        self.is_active = False
        self.save()

    def activate(self):
        self.is_active = True
        self.save()