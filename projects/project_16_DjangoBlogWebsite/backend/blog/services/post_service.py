from django.core.exceptions import ObjectDoesNotExist
from django.db import transaction
from django.db.models import Q
from typing import List, Optional, Dict, Any
from datetime import datetime
from backend.blog.models import Post, Comment
from backend.blog.serializers import PostSerializer, CommentSerializer
from backend.users.models import User
from rest_framework.exceptions import ValidationError, PermissionDenied, NotFound

class PostService:
    """
    Service layer for Post operations with business logic and validation
    """

    @staticmethod
    def create_post(user: User, data: Dict[str, Any]) -> Post:
        """
        Create a new post
        """
        if not user.is_authenticated:
            raise PermissionDenied("Authentication required")

        serializer = PostSerializer(data=data, context={'user': user})
        serializer.is_valid(raise_exception=True)

        with transaction.atomic():
            post = serializer.save(author=user)
            return post

    @staticmethod
    def get_post(post_id: int) -> Post:
        """
        Retrieve a single post by ID
        """
        try:
            return Post.objects.get(id=post_id)
        except ObjectDoesNotExist:
            raise NotFound("Post not found")

    @staticmethod
    def get_all_posts(page: int = 1, page_size: int = 10, search: str = None) -> Dict[str, Any]:
        """
        Retrieve all posts with pagination and search
        """
        queryset = Post.objects.filter(status='published').order_by('-created_at')

        if search:
            queryset = queryset.filter(
                Q(title__icontains=search) |
                Q(content__icontains=search) |
                Q(author__username__icontains=search)
            )

        paginator = Paginator(queryset, page_size)
        page_obj = paginator.get_page(page)

        serializer = PostSerializer(page_obj, many=True)
        return {
            'results': serializer.data,
            'count': queryset.count(),
            'page': page,
            'total_pages': paginator.num_pages
        }

    @staticmethod
    def update_post(user: User, post_id: int, data: Dict[str, Any]) -> Post:
        """
        Update an existing post
        """
        post = PostService.get_post(post_id)

        if post.author != user:
            raise PermissionDenied("You can only edit your own posts")

        serializer = PostSerializer(post, data=data, partial=True, context={'user': user})
        serializer.is_valid(raise_exception=True)

        with transaction.atomic():
            updated_post = serializer.save()
            return updated_post

    @staticmethod
    def delete_post(user: User, post_id: int) -> None:
        """
        Delete a post
        """
        post = PostService.get_post(post_id)

        if post.author != user:
            raise PermissionDenied("You can only delete your own posts")

        with transaction.atomic():
            post.delete()

    @staticmethod
    def publish_post(user: User, post_id: int) -> Post:
        """
        Publish a post
        """
        post = PostService.get_post(post_id)

        if post.author != user:
            raise PermissionDenied("You can only publish your own posts")

        post.status = 'published'
        post.published_at = datetime.now()
        post.save()

        return post

    @staticmethod
    def unpublish_post(user: User, post_id: int) -> Post:
        """
        Unpublish a post
        """
        post = PostService.get_post(post_id)

        if post.author != user:
            raise PermissionDenied("You can only unpublish your own posts")

        post.status = 'draft'
        post.published_at = None
        post.save()

        return post

    @staticmethod
    def get_user_posts(user: User, page: int = 1, page_size: int = 10) -> Dict[str, Any]:
        """
        Retrieve all posts by a specific user
        """
        if not user.is_authenticated:
            raise PermissionDenied("Authentication required")

        queryset = Post.objects.filter(author=user).order_by('-created_at')
        paginator = Paginator(queryset, page_size)
        page_obj = paginator.get_page(page)

        serializer = PostSerializer(page_obj, many=True)
        return {
            'results': serializer.data,
            'count': queryset.count(),
            'page': page,
            'total_pages': paginator.num_pages
        }

class CommentService:
    """
    Service layer for Comment operations
    """

    @staticmethod
    def create_comment(user: User, post_id: int, data: Dict[str, Any]) -> Comment:
        """
        Create a new comment on a post
        """
        if not user.is_authenticated:
            raise PermissionDenied("Authentication required")

        post = PostService.get_post(post_id)

        serializer = CommentSerializer(data=data, context={'user': user, 'post': post})
        serializer.is_valid(raise_exception=True)

        with transaction.atomic():
            comment = serializer.save(author=user, post=post)
            return comment

    @staticmethod
    def get_comments(post_id: int, page: int = 1, page_size: int = 10) -> Dict[str, Any]:
        """
        Retrieve all comments for a post
        """
        post = PostService.get_post(post_id)
        queryset = Comment.objects.filter(post=post).order_by('created_at')

        paginator = Paginator(queryset, page_size)
        page_obj = paginator.get_page(page)

        serializer = CommentSerializer(page_obj, many=True)
        return {
            'results': serializer.data,
            'count': queryset.count(),
            'page': page,
            'total_pages': paginator.num_pages
        }

    @staticmethod
    def update_comment(user: User, comment_id: int, data: Dict[str, Any]) -> Comment:
        """
        Update an existing comment
        """
        comment = CommentService.get_comment(comment_id)

        if comment.author != user:
            raise PermissionDenied("You can only edit your own comments")

        serializer = CommentSerializer(comment, data=data, partial=True, context={'user': user})
        serializer.is_valid(raise_exception=True)

        with transaction.atomic():
            updated_comment = serializer.save()
            return updated_comment

    @staticmethod
    def delete_comment(user: User, comment_id: int) -> None:
        """
        Delete a comment
        """
        comment = CommentService.get_comment(comment_id)

        if comment.author != user:
            raise PermissionDenied("You can only delete your own comments")

        with transaction.atomic():
            comment.delete()

    @staticmethod
    def get_comment(comment_id: int) -> Comment:
        """
        Retrieve a single comment by ID
        """
        try:
            return Comment.objects.get(id=comment_id)
        except ObjectDoesNotExist:
            raise NotFound("Comment not found")

from django.core.paginator import Paginator