from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from django.core.validators import MinLengthValidator

class Post(models.Model):
    """
    Model representing a blog post.
    """
    title = models.CharField(
        max_length=200,
        validators=[MinLengthValidator(5)],
        help_text="Title of the blog post (min 5 characters)"
    )
    content = models.TextField(
        validators=[MinLengthValidator(10)],
        help_text="Content of the blog post (min 10 characters)"
    )
    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='posts',
        help_text="User who created the post"
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="Date and time when the post was created"
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        help_text="Date and time when the post was last updated"
    )
    published_date = models.DateTimeField(
        null=True,
        blank=True,
        help_text="Date and time when the post was published"
    )
    is_published = models.BooleanField(
        default=False,
        help_text="Whether the post is published"
    )
    slug = models.SlugField(
        max_length=200,
        unique=True,
        help_text="URL-friendly identifier for the post"
    )

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Blog Post'
        verbose_name_plural = 'Blog Posts'

    def __str__(self):
        return self.title

    def publish(self):
        """
        Publish the post by setting published_date to now and is_published to True.
        """
        self.published_date = timezone.now()
        self.is_published = True
        self.save()

    def unpublish(self):
        """
        Unpublish the post by setting published_date to None and is_published to False.
        """
        self.published_date = None
        self.is_published = False
        self.save()

    def get_absolute_url(self):
        """
        Get the absolute URL for the post.
        """
        from django.urls import reverse
        return reverse('post_detail', kwargs={'slug': self.slug})