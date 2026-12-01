from django.db import models
from django.contrib.auth import get_user_model
from django.core.validators import MinLengthValidator
from django.utils import timezone
from django.urls import reverse

User = get_user_model()

class Category(models.Model):
    """
    Model representing a blog category.
    """
    name = models.CharField(
        max_length=100,
        unique=True,
        help_text="The name of the category"
    )
    slug = models.SlugField(
        max_length=100,
        unique=True,
        help_text="URL-friendly version of the category name"
    )
    description = models.TextField(
        blank=True,
        help_text="Description of the category"
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="When the category was created"
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        help_text="When the category was last updated"
    )

    class Meta:
        verbose_name = "Category"
        verbose_name_plural = "Categories"
        ordering = ['name']

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse('blog:category_detail', kwargs={'slug': self.slug})

class Post(models.Model):
    """
    Model representing a blog post.
    """
    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('published', 'Published'),
        ('archived', 'Archived'),
    ]

    title = models.CharField(
        max_length=200,
        help_text="The title of the blog post"
    )
    slug = models.SlugField(
        max_length=200,
        unique_for_date='publish_date',
        help_text="URL-friendly version of the post title"
    )
    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='blog_posts',
        help_text="The user who wrote the post"
    )
    content = models.TextField(
        validators=[MinLengthValidator(10)],
        help_text="The main content of the blog post"
    )
    excerpt = models.TextField(
        blank=True,
        help_text="A short summary of the blog post"
    )
    status = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES,
        default='draft',
        help_text="The publication status of the post"
    )
    categories = models.ManyToManyField(
        Category,
        related_name='posts',
        blank=True,
        help_text="Categories this post belongs to"
    )
    publish_date = models.DateTimeField(
        default=timezone.now,
        help_text="When the post was published"
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="When the post was created"
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        help_text="When the post was last updated"
    )
    featured_image = models.ImageField(
        upload_to='blog_images/%Y/%m/%d/',
        blank=True,
        null=True,
        help_text="Featured image for the blog post"
    )
    meta_title = models.CharField(
        max_length=200,
        blank=True,
        help_text="SEO meta title for the post"
    )
    meta_description = models.CharField(
        max_length=300,
        blank=True,
        help_text="SEO meta description for the post"
    )

    class Meta:
        verbose_name = "Post"
        verbose_name_plural = "Posts"
        ordering = ['-publish_date']
        indexes = [
            models.Index(fields=['-publish_date']),
            models.Index(fields=['status']),
        ]

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse('blog:post_detail', kwargs={
            'year': self.publish_date.year,
            'month': self.publish_date.month,
            'day': self.publish_date.day,
            'slug': self.slug
        })

    def is_published(self):
        return self.status == 'published' and self.publish_date <= timezone.now()

class Comment(models.Model):
    """
    Model representing a comment on a blog post.
    """
    post = models.ForeignKey(
        Post,
        on_delete=models.CASCADE,
        related_name='comments',
        help_text="The blog post this comment belongs to"
    )
    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='comments',
        help_text="The user who wrote the comment"
    )
    content = models.TextField(
        validators=[MinLengthValidator(5)],
        help_text="The content of the comment"
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="When the comment was created"
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        help_text="When the comment was last updated"
    )
    active = models.BooleanField(
        default=True,
        help_text="Whether the comment is visible"
    )

    class Meta:
        verbose_name = "Comment"
        verbose_name_plural = "Comments"
        ordering = ['created_at']

    def __str__(self):
        return f"Comment by {self.author.username} on {self.post.title}"

class PostView(models.Model):
    """
    Model to track views of blog posts.
    """
    post = models.ForeignKey(
        Post,
        on_delete=models.CASCADE,
        related_name='views',
        help_text="The blog post that was viewed"
    )
    ip_address = models.GenericIPAddressField(
        blank=True,
        null=True,
        help_text="IP address of the viewer"
    )
    user_agent = models.TextField(
        blank=True,
        help_text="User agent string of the browser"
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="When the view was recorded"
    )

    class Meta:
        verbose_name = "Post View"
        verbose_name_plural = "Post Views"
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['post', '-created_at']),
        ]

    def __str__(self):
        return f"View of {self.post.title} by {self.ip_address or 'unknown'}"