from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import MinLengthValidator
from django.utils.translation import gettext_lazy as _

class User(AbstractUser):
    """
    Custom user model extending Django's AbstractUser.
    """
    bio = models.TextField(_('bio'), max_length=500, blank=True)
    profile_picture = models.ImageField(
        _('profile picture'),
        upload_to='profile_pictures/',
        null=True,
        blank=True
    )
    website = models.URLField(_('website'), blank=True)
    twitter = models.CharField(_('twitter'), max_length=15, blank=True)
    github = models.CharField(_('github'), max_length=39, blank=True)

    class Meta:
        verbose_name = _('user')
        verbose_name_plural = _('users')

    def __str__(self):
        return self.username

class Category(models.Model):
    """
    Model representing a blog post category.
    """
    name = models.CharField(
        _('name'),
        max_length=100,
        unique=True,
        validators=[MinLengthValidator(3)]
    )
    slug = models.SlugField(
        _('slug'),
        unique=True,
        validators=[MinLengthValidator(3)]
    )
    description = models.TextField(_('description'), blank=True)
    created_at = models.DateTimeField(_('created at'), auto_now_add=True)
    updated_at = models.DateTimeField(_('updated at'), auto_now=True)

    class Meta:
        verbose_name = _('category')
        verbose_name_plural = _('categories')
        ordering = ['name']

    def __str__(self):
        return self.name

class Tag(models.Model):
    """
    Model representing a blog post tag.
    """
    name = models.CharField(
        _('name'),
        max_length=50,
        unique=True,
        validators=[MinLengthValidator(2)]
    )
    slug = models.SlugField(
        _('slug'),
        unique=True,
        validators=[MinLengthValidator(2)]
    )
    created_at = models.DateTimeField(_('created at'), auto_now_add=True)
    updated_at = models.DateTimeField(_('updated at'), auto_now=True)

    class Meta:
        verbose_name = _('tag')
        verbose_name_plural = _('tags')
        ordering = ['name']

    def __str__(self):
        return self.name

class Post(models.Model):
    """
    Model representing a blog post.
    """
    class Status(models.TextChoices):
        DRAFT = 'DF', _('Draft')
        PUBLISHED = 'PB', _('Published')
        ARCHIVED = 'AR', _('Archived')

    title = models.CharField(
        _('title'),
        max_length=200,
        validators=[MinLengthValidator(5)]
    )
    slug = models.SlugField(
        _('slug'),
        unique_for_date='created_at',
        validators=[MinLengthValidator(5)]
    )
    author = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name='posts',
        verbose_name=_('author')
    )
    content = models.TextField(
        _('content'),
        validators=[MinLengthValidator(10)]
    )
    excerpt = models.TextField(
        _('excerpt'),
        max_length=300,
        blank=True,
        help_text=_('A short summary of the post')
    )
    status = models.CharField(
        _('status'),
        max_length=2,
        choices=Status.choices,
        default=Status.DRAFT
    )
    categories = models.ManyToManyField(
        Category,
        related_name='posts',
        verbose_name=_('categories')
    )
    tags = models.ManyToManyField(
        Tag,
        related_name='posts',
        blank=True,
        verbose_name=_('tags')
    )
    featured_image = models.ImageField(
        _('featured image'),
        upload_to='post_images/',
        null=True,
        blank=True
    )
    created_at = models.DateTimeField(_('created at'), auto_now_add=True)
    updated_at = models.DateTimeField(_('updated at'), auto_now=True)
    published_at = models.DateTimeField(_('published at'), null=True, blank=True)

    class Meta:
        verbose_name = _('post')
        verbose_name_plural = _('posts')
        ordering = ['-published_at']
        indexes = [
            models.Index(fields=['-published_at']),
            models.Index(fields=['status']),
            models.Index(fields=['author']),
        ]

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        """
        Override save method to set published_at when status changes to PUBLISHED.
        """
        if self.status == Post.Status.PUBLISHED and not self.published_at:
            self.published_at = models.DateTimeField.now()
        super().save(*args, **kwargs)

class Comment(models.Model):
    """
    Model representing a comment on a blog post.
    """
    post = models.ForeignKey(
        Post,
        on_delete=models.CASCADE,
        related_name='comments',
        verbose_name=_('post')
    )
    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='comments',
        verbose_name=_('author')
    )
    content = models.TextField(
        _('content'),
        validators=[MinLengthValidator(5)]
    )
    created_at = models.DateTimeField(_('created at'), auto_now_add=True)
    updated_at = models.DateTimeField(_('updated at'), auto_now=True)
    is_approved = models.BooleanField(
        _('is approved'),
        default=False
    )
    parent = models.ForeignKey(
        'self',
        null=True,
        blank=True,
        on_delete=models.CASCADE,
        related_name='replies',
        verbose_name=_('parent')
    )

    class Meta:
        verbose_name = _('comment')
        verbose_name_plural = _('comments')
        ordering = ['created_at']
        indexes = [
            models.Index(fields=['post']),
            models.Index(fields=['author']),
            models.Index(fields=['created_at']),
        ]

    def __str__(self):
        return f"Comment by {self.author.username} on {self.post.title}"

class Like(models.Model):
    """
    Model representing a like on a blog post or comment.
    """
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='likes',
        verbose_name=_('user')
    )
    post = models.ForeignKey(
        Post,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='likes',
        verbose_name=_('post')
    )
    comment = models.ForeignKey(
        Comment,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='likes',
        verbose_name=_('comment')
    )
    created_at = models.DateTimeField(_('created at'), auto_now_add=True)

    class Meta:
        verbose_name = _('like')
        verbose_name_plural = _('likes')
        unique_together = ('user', 'post', 'comment')
        constraints = [
            models.UniqueConstraint(
                fields=['user', 'post'],
                name='unique_post_like',
                condition=models.Q(comment__isnull=True)
            ),
            models.UniqueConstraint(
                fields=['user', 'comment'],
                name='unique_comment_like',
                condition=models.Q(post__isnull=True)
            )
        ]
        indexes = [
            models.Index(fields=['user']),
            models.Index(fields=['post']),
            models.Index(fields=['comment']),
            models.Index(fields=['created_at']),
        ]

    def __str__(self):
        if self.post:
            return f"Like by {self.user.username} on post {self.post.title}"
        elif self.comment:
            return f"Like by {self.user.username} on comment {self.comment.id}"
        return f"Like by {self.user.username}"