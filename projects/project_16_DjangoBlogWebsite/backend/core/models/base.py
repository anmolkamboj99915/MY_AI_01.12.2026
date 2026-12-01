from django.db import models
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _

class BaseModel(models.Model):
    """
    Base model providing common fields and functionality for all models
    """
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_("Created at"))
    updated_at = models.DateTimeField(auto_now=True, verbose_name=_("Updated at"))
    is_active = models.BooleanField(default=True, verbose_name=_("Is active"))
    is_deleted = models.BooleanField(default=False, verbose_name=_("Is deleted"))

    class Meta:
        abstract = True
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.__class__.__name__} (ID: {self.id})"

    def soft_delete(self):
        """Soft delete the model instance"""
        self.is_deleted = True
        self.save()

    def restore(self):
        """Restore a soft deleted model instance"""
        self.is_deleted = False
        self.save()

    def clean(self):
        """Validate model before saving"""
        super().clean()
        if self.is_deleted and not self.is_active:
            raise ValidationError(
                _("Cannot have both is_deleted and is_active set to False")
            )

class TimestampedModel(BaseModel):
    """
    Model with timestamp fields only
    """
    class Meta:
        abstract = True

class AuditableModel(BaseModel):
    """
    Model with creator and updater tracking
    """
    created_by = models.ForeignKey(
        'auth.User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='created_%(class)s_set',
        verbose_name=_("Created by")
    )
    updated_by = models.ForeignKey(
        'auth.User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='updated_%(class)s_set',
        verbose_name=_("Updated by")
    )

    class Meta:
        abstract = True

class SlugModel(BaseModel):
    """
    Model with slug field for URL-friendly identifiers
    """
    slug = models.SlugField(
        max_length=200,
        unique=True,
        verbose_name=_("Slug")
    )

    class Meta:
        abstract = True

    def save(self, *args, **kwargs):
        if not self.slug:
            from django.utils.text import slugify
            self.slug = slugify(self.__str__())
        super().save(*args, **kwargs)

class StatusModel(BaseModel):
    """
    Model with status field for state management
    """
    class Status(models.TextChoices):
        DRAFT = 'DRAFT', _('Draft')
        PUBLISHED = 'PUBLISHED', _('Published')
        ARCHIVED = 'ARCHIVED', _('Archived')
        DELETED = 'DELETED', _('Deleted')

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.DRAFT,
        verbose_name=_("Status")
    )

    class Meta:
        abstract = True

    def publish(self):
        self.status = self.Status.PUBLISHED
        self.save()

    def archive(self):
        self.status = self.Status.ARCHIVED
        self.save()

    def draft(self):
        self.status = self.Status.DRAFT
        self.save()