"""
Core services initialization for the Django blog website.
This module provides service layer abstractions and utilities.
"""

from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils.translation import gettext_lazy as _

from backend.core.models import Post, Comment, Category

class PostService:
    """Service layer for Post model operations."""

    @staticmethod
    def create_post(data):
        """Create a new blog post."""
        try:
            with transaction.atomic():
                post = Post.objects.create(
                    title=data.get('title'),
                    content=data.get('content'),
                    author=data.get('author'),
                    status=data.get('status', 'draft'),
                    category=data.get('category')
                )
                return post
        except Exception as e:
            raise ValidationError(_("Failed to create post: %s") % str(e))

    @staticmethod
    def update_post(post_id, data):
        """Update an existing blog post."""
        try:
            with transaction.atomic():
                post = Post.objects.get(id=post_id)
                for field, value in data.items():
                    setattr(post, field, value)
                post.save()
                return post
        except Post.DoesNotExist:
            raise ValidationError(_("Post not found"))
        except Exception as e:
            raise ValidationError(_("Failed to update post: %s") % str(e))

    @staticmethod
    def delete_post(post_id):
        """Delete a blog post."""
        try:
            with transaction.atomic():
                post = Post.objects.get(id=post_id)
                post.delete()
                return True
        except Post.DoesNotExist:
            raise ValidationError(_("Post not found"))
        except Exception as e:
            raise ValidationError(_("Failed to delete post: %s") % str(e))

    @staticmethod
    def get_post(post_id):
        """Retrieve a single blog post by ID."""
        try:
            return Post.objects.get(id=post_id)
        except Post.DoesNotExist:
            raise ValidationError(_("Post not found"))

    @staticmethod
    def list_posts(filters=None):
        """List blog posts with optional filters."""
        queryset = Post.objects.all()

        if filters:
            if 'category' in filters:
                queryset = queryset.filter(category__name=filters['category'])
            if 'author' in filters:
                queryset = queryset.filter(author=filters['author'])
            if 'status' in filters:
                queryset = queryset.filter(status=filters['status'])

        return queryset.order_by('-created_at')

class CommentService:
    """Service layer for Comment model operations."""

    @staticmethod
    def create_comment(data):
        """Create a new comment on a post."""
        try:
            with transaction.atomic():
                comment = Comment.objects.create(
                    post=data.get('post'),
                    author=data.get('author'),
                    content=data.get('content'),
                    status=data.get('status', 'pending')
                )
                return comment
        except Exception as e:
            raise ValidationError(_("Failed to create comment: %s") % str(e))

    @staticmethod
    def update_comment(comment_id, data):
        """Update an existing comment."""
        try:
            with transaction.atomic():
                comment = Comment.objects.get(id=comment_id)
                for field, value in data.items():
                    setattr(comment, field, value)
                comment.save()
                return comment
        except Comment.DoesNotExist:
            raise ValidationError(_("Comment not found"))
        except Exception as e:
            raise ValidationError(_("Failed to update comment: %s") % str(e))

    @staticmethod
    def delete_comment(comment_id):
        """Delete a comment."""
        try:
            with transaction.atomic():
                comment = Comment.objects.get(id=comment_id)
                comment.delete()
                return True
        except Comment.DoesNotExist:
            raise ValidationError(_("Comment not found"))
        except Exception as e:
            raise ValidationError(_("Failed to delete comment: %s") % str(e))

    @staticmethod
    def get_comment(comment_id):
        """Retrieve a single comment by ID."""
        try:
            return Comment.objects.get(id=comment_id)
        except Comment.DoesNotExist:
            raise ValidationError(_("Comment not found"))

    @staticmethod
    def list_comments(post_id=None, filters=None):
        """List comments with optional post filter and other filters."""
        queryset = Comment.objects.all()

        if post_id:
            queryset = queryset.filter(post__id=post_id)

        if filters:
            if 'status' in filters:
                queryset = queryset.filter(status=filters['status'])
            if 'author' in filters:
                queryset = queryset.filter(author=filters['author'])

        return queryset.order_by('created_at')

class CategoryService:
    """Service layer for Category model operations."""

    @staticmethod
    def create_category(data):
        """Create a new category."""
        try:
            with transaction.atomic():
                category = Category.objects.create(
                    name=data.get('name'),
                    description=data.get('description', '')
                )
                return category
        except Exception as e:
            raise ValidationError(_("Failed to create category: %s") % str(e))

    @staticmethod
    def update_category(category_id, data):
        """Update an existing category."""
        try:
            with transaction.atomic():
                category = Category.objects.get(id=category_id)
                for field, value in data.items():
                    setattr(category, field, value)
                category.save()
                return category
        except Category.DoesNotExist:
            raise ValidationError(_("Category not found"))
        except Exception as e:
            raise ValidationError(_("Failed to update category: %s") % str(e))

    @staticmethod
    def delete_category(category_id):
        """Delete a category."""
        try:
            with transaction.atomic():
                category = Category.objects.get(id=category_id)
                category.delete()
                return True
        except Category.DoesNotExist:
            raise ValidationError(_("Category not found"))
        except Exception as e:
            raise ValidationError(_("Failed to delete category: %s") % str(e))

    @staticmethod
    def get_category(category_id):
        """Retrieve a single category by ID."""
        try:
            return Category.objects.get(id=category_id)
        except Category.DoesNotExist:
            raise ValidationError(_("Category not found"))

    @staticmethod
    def list_categories(filters=None):
        """List categories with optional filters."""
        queryset = Category.objects.all()

        if filters:
            if 'name' in filters:
                queryset = queryset.filter(name__icontains=filters['name'])

        return queryset.order_by('name')

__all__ = [
    'PostService',
    'CommentService',
    'CategoryService'
]