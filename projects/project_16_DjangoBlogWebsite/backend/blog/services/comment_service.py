from django.db import transaction
from django.core.exceptions import ValidationError
from blog.models import Comment, Post
from typing import Optional, Dict, Any

class CommentService:
    """
    Service layer for handling comment-related business logic.
    """

    @staticmethod
    def create_comment(user, post_id: int, content: str, parent_id: Optional[int] = None) -> Dict[str, Any]:
        """
        Create a new comment for a post.

        Args:
            user: Authenticated user
            post_id: ID of the post to comment on
            content: Comment content
            parent_id: Optional ID of parent comment for replies

        Returns:
            Dict containing created comment data

        Raises:
            ValidationError: If validation fails
            Exception: For other errors
        """
        try:
            with transaction.atomic():
                post = Post.objects.get(id=post_id)

                # Validate parent comment if provided
                if parent_id is not None:
                    parent_comment = Comment.objects.get(id=parent_id)
                    if parent_comment.post_id != post_id:
                        raise ValidationError("Parent comment must belong to the same post")
                else:
                    parent_comment = None

                comment = Comment(
                    user=user,
                    post=post,
                    content=content,
                    parent=parent_comment
                )
                comment.full_clean()
                comment.save()

                return {
                    'id': comment.id,
                    'user': user.username,
                    'post': post.id,
                    'content': comment.content,
                    'created_at': comment.created_at,
                    'updated_at': comment.updated_at,
                    'parent': parent_comment.id if parent_comment else None
                }
        except Post.DoesNotExist:
            raise ValidationError("Post does not exist")
        except Comment.DoesNotExist:
            raise ValidationError("Parent comment does not exist")
        except Exception as e:
            raise Exception(f"Failed to create comment: {str(e)}")

    @staticmethod
    def get_comments_by_post(post_id: int, limit: Optional[int] = None, offset: int = 0) -> Dict[str, Any]:
        """
        Retrieve comments for a specific post.

        Args:
            post_id: ID of the post
            limit: Maximum number of comments to return
            offset: Number of comments to skip

        Returns:
            Dict containing comments data and pagination info
        """
        try:
            post = Post.objects.get(id=post_id)
            queryset = Comment.objects.filter(post=post, parent__isnull=True)

            # Apply pagination
            total = queryset.count()
            if limit:
                queryset = queryset[offset:offset + limit]

            comments = [{
                'id': comment.id,
                'user': comment.user.username,
                'content': comment.content,
                'created_at': comment.created_at,
                'updated_at': comment.updated_at,
                'replies_count': Comment.objects.filter(parent=comment).count()
            } for comment in queryset]

            return {
                'comments': comments,
                'total': total,
                'limit': limit,
                'offset': offset,
                'has_more': offset + limit < total if limit else False
            }
        except Post.DoesNotExist:
            raise ValidationError("Post does not exist")
        except Exception as e:
            raise Exception(f"Failed to retrieve comments: {str(e)}")

    @staticmethod
    def get_comment_replies(comment_id: int, limit: Optional[int] = None, offset: int = 0) -> Dict[str, Any]:
        """
        Retrieve replies for a specific comment.

        Args:
            comment_id: ID of the parent comment
            limit: Maximum number of replies to return
            offset: Number of replies to skip

        Returns:
            Dict containing replies data and pagination info
        """
        try:
            parent_comment = Comment.objects.get(id=comment_id)
            queryset = Comment.objects.filter(parent=parent_comment)

            # Apply pagination
            total = queryset.count()
            if limit:
                queryset = queryset[offset:offset + limit]

            replies = [{
                'id': reply.id,
                'user': reply.user.username,
                'content': reply.content,
                'created_at': reply.created_at,
                'updated_at': reply.updated_at
            } for reply in queryset]

            return {
                'replies': replies,
                'total': total,
                'limit': limit,
                'offset': offset,
                'has_more': offset + limit < total if limit else False
            }
        except Comment.DoesNotExist:
            raise ValidationError("Comment does not exist")
        except Exception as e:
            raise Exception(f"Failed to retrieve comment replies: {str(e)}")

    @staticmethod
    def update_comment(user, comment_id: int, content: str) -> Dict[str, Any]:
        """
        Update an existing comment.

        Args:
            user: Authenticated user
            comment_id: ID of the comment to update
            content: New comment content

        Returns:
            Dict containing updated comment data

        Raises:
            ValidationError: If validation fails or user doesn't own comment
        """
        try:
            comment = Comment.objects.get(id=comment_id)

            if comment.user != user:
                raise ValidationError("You can only update your own comments")

            comment.content = content
            comment.full_clean()
            comment.save()

            return {
                'id': comment.id,
                'user': user.username,
                'content': comment.content,
                'updated_at': comment.updated_at
            }
        except Comment.DoesNotExist:
            raise ValidationError("Comment does not exist")
        except Exception as e:
            raise Exception(f"Failed to update comment: {str(e)}")

    @staticmethod
    def delete_comment(user, comment_id: int) -> bool:
        """
        Delete a comment.

        Args:
            user: Authenticated user
            comment_id: ID of the comment to delete

        Returns:
            True if deletion was successful

        Raises:
            ValidationError: If user doesn't own comment or comment doesn't exist
        """
        try:
            comment = Comment.objects.get(id=comment_id)

            if comment.user != user:
                raise ValidationError("You can only delete your own comments")

            comment.delete()
            return True
        except Comment.DoesNotExist:
            raise ValidationError("Comment does not exist")
        except Exception as e:
            raise Exception(f"Failed to delete comment: {str(e)}")