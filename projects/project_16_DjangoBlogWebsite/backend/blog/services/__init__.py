"""
Blog services module for the Django blog website.
Provides core business logic and service layer for blog operations.
"""

from django.core.exceptions import ValidationError
from django.db import transaction
from typing import List, Optional, Dict, Any
from datetime import datetime

from backend.blog.models import Post, Comment, Category, Tag
from backend.blog.exceptions import (
    PostNotFoundError,
    CommentNotFoundError,
    CategoryNotFoundError,
    TagNotFoundError,
    ValidationServiceError
)

class PostService:
    """Service layer for blog post operations."""

    @staticmethod
    def create_post(title: str, content: str, author_id: int, category_id: int,
                   tags: Optional[List[int]] = None) -> Post:
        """
        Create a new blog post.

        Args:
            title: Title of the post
            content: Content of the post
            author_id: ID of the author
            category_id: ID of the category
            tags: List of tag IDs to associate with the post

        Returns:
            Created Post instance

        Raises:
            ValidationServiceError: If validation fails
            PostNotFoundError: If category or tags are not found
        """
        try:
            # Validate required fields
            if not title or not content:
                raise ValidationServiceError("Title and content are required")

            if not author_id:
                raise ValidationServiceError("Author ID is required")

            if not category_id:
                raise ValidationServiceError("Category ID is required")

            # Validate category exists
            try:
                category = Category.objects.get(id=category_id)
            except Category.DoesNotExist:
                raise CategoryNotFoundError(f"Category with ID {category_id} not found")

            # Validate tags if provided
            tag_objects = []
            if tags:
                tag_objects = []
                for tag_id in tags:
                    try:
                        tag = Tag.objects.get(id=tag_id)
                        tag_objects.append(tag)
                    except Tag.DoesNotExist:
                        raise TagNotFoundError(f"Tag with ID {tag_id} not found")

            # Create post
            post = Post.objects.create(
                title=title,
                content=content,
                author_id=author_id,
                category=category
            )

            # Add tags
            if tag_objects:
                post.tags.set(tag_objects)

            return post

        except ValidationError as e:
            raise ValidationServiceError(str(e))
        except Exception as e:
            raise ValidationServiceError(f"Failed to create post: {str(e)}")

    @staticmethod
    def update_post(post_id: int, title: Optional[str] = None, content: Optional[str] = None,
                   category_id: Optional[int] = None, tags: Optional[List[int]] = None) -> Post:
        """
        Update an existing blog post.

        Args:
            post_id: ID of the post to update
            title: New title (optional)
            content: New content (optional)
            category_id: New category ID (optional)
            tags: List of new tag IDs (optional)

        Returns:
            Updated Post instance

        Raises:
            ValidationServiceError: If validation fails
            PostNotFoundError: If post, category, or tags are not found
        """
        try:
            # Get post
            try:
                post = Post.objects.get(id=post_id)
            except Post.DoesNotExist:
                raise PostNotFoundError(f"Post with ID {post_id} not found")

            # Update fields if provided
            if title is not None:
                if not title.strip():
                    raise ValidationServiceError("Title cannot be empty")
                post.title = title

            if content is not None:
                if not content.strip():
                    raise ValidationServiceError("Content cannot be empty")
                post.content = content

            # Update category if provided
            if category_id is not None:
                try:
                    category = Category.objects.get(id=category_id)
                    post.category = category
                except Category.DoesNotExist:
                    raise CategoryNotFoundError(f"Category with ID {category_id} not found")

            # Update tags if provided
            if tags is not None:
                tag_objects = []
                for tag_id in tags:
                    try:
                        tag = Tag.objects.get(id=tag_id)
                        tag_objects.append(tag)
                    except Tag.DoesNotExist:
                        raise TagNotFoundError(f"Tag with ID {tag_id} not found")
                post.tags.set(tag_objects)

            post.save()
            return post

        except ValidationError as e:
            raise ValidationServiceError(str(e))
        except Exception as e:
            raise ValidationServiceError(f"Failed to update post: {str(e)}")

    @staticmethod
    def delete_post(post_id: int) -> bool:
        """
        Delete a blog post.

        Args:
            post_id: ID of the post to delete

        Returns:
            True if deletion was successful

        Raises:
            PostNotFoundError: If post is not found
            ValidationServiceError: If deletion fails
        """
        try:
            # Get post
            try:
                post = Post.objects.get(id=post_id)
            except Post.DoesNotExist:
                raise PostNotFoundError(f"Post with ID {post_id} not found")

            post.delete()
            return True

        except Exception as e:
            raise ValidationServiceError(f"Failed to delete post: {str(e)}")

    @staticmethod
    def get_post_by_id(post_id: int) -> Post:
        """
        Retrieve a post by its ID.

        Args:
            post_id: ID of the post to retrieve

        Returns:
            Post instance

        Raises:
            PostNotFoundError: If post is not found
        """
        try:
            post = Post.objects.get(id=post_id)
            return post
        except Post.DoesNotExist:
            raise PostNotFoundError(f"Post with ID {post_id} not found")

    @staticmethod
    def get_all_posts(limit: Optional[int] = None, offset: Optional[int] = None) -> List[Post]:
        """
        Retrieve all posts with optional pagination.

        Args:
            limit: Maximum number of posts to return
            offset: Number of posts to skip

        Returns:
            List of Post instances
        """
        queryset = Post.objects.all().order_by('-created_at')

        if limit is not None:
            queryset = queryset[:limit]
        if offset is not None:
            queryset = queryset[offset:]

        return list(queryset)

    @staticmethod
    def get_posts_by_category(category_id: int) -> List[Post]:
        """
        Retrieve posts by category.

        Args:
            category_id: ID of the category

        Returns:
            List of Post instances

        Raises:
            CategoryNotFoundError: If category is not found
        """
        try:
            category = Category.objects.get(id=category_id)
            return list(Post.objects.filter(category=category).order_by('-created_at'))
        except Category.DoesNotExist:
            raise CategoryNotFoundError(f"Category with ID {category_id} not found")

    @staticmethod
    def get_posts_by_tag(tag_id: int) -> List[Post]:
        """
        Retrieve posts by tag.

        Args:
            tag_id: ID of the tag

        Returns:
            List of Post instances

        Raises:
            TagNotFoundError: If tag is not found
        """
        try:
            tag = Tag.objects.get(id=tag_id)
            return list(Post.objects.filter(tags=tag).order_by('-created_at'))
        except Tag.DoesNotExist:
            raise TagNotFoundError(f"Tag with ID {tag_id} not found")

    @staticmethod
    def get_posts_by_author(author_id: int) -> List[Post]:
        """
        Retrieve posts by author.

        Args:
            author_id: ID of the author

        Returns:
            List of Post instances
        """
        return list(Post.objects.filter(author_id=author_id).order_by('-created_at'))

    @staticmethod
    def search_posts(query: str) -> List[Post]:
        """
        Search posts by title or content.

        Args:
            query: Search query

        Returns:
            List of matching Post instances
        """
        if not query:
            return []

        return list(Post.objects.filter(
            title__icontains=query
        ).order_by('-created_at'))

class CommentService:
    """Service layer for blog comment operations."""

    @staticmethod
    def create_comment(post_id: int, author_id: int, content: str) -> Comment:
        """
        Create a new comment on a post.

        Args:
            post_id: ID of the post to comment on
            author_id: ID of the comment author
            content: Comment content

        Returns:
            Created Comment instance

        Raises:
            ValidationServiceError: If validation fails
            PostNotFoundError: If post is not found
        """
        try:
            # Validate required fields
            if not content or not content.strip():
                raise ValidationServiceError("Comment content is required")

            if not author_id:
                raise ValidationServiceError("Author ID is required")

            # Validate post exists
            try:
                post = Post.objects.get(id=post_id)
            except Post.DoesNotExist:
                raise PostNotFoundError(f"Post with ID {post_id} not found")

            # Create comment
            comment = Comment.objects.create(
                post=post,
                author_id=author_id,
                content=content
            )

            return comment

        except ValidationError as e:
            raise ValidationServiceError(str(e))
        except Exception as e:
            raise ValidationServiceError(f"Failed to create comment: {str(e)}")

    @staticmethod
    def update_comment(comment_id: int, content: str) -> Comment:
        """
        Update an existing comment.

        Args:
            comment_id: ID of the comment to update
            content: New comment content

        Returns:
            Updated Comment instance

        Raises:
            ValidationServiceError: If validation fails
            CommentNotFoundError: If comment is not found
        """
        try:
            # Validate required fields
            if not content or not content.strip():
                raise ValidationServiceError("Comment content is required")

            # Get comment
            try:
                comment = Comment.objects.get(id=comment_id)
            except Comment.DoesNotExist:
                raise CommentNotFoundError(f"Comment with ID {comment_id} not found")

            comment.content = content
            comment.save()
            return comment

        except ValidationError as e:
            raise ValidationServiceError(str(e))
        except Exception as e:
            raise ValidationServiceError(f"Failed to update comment: {str(e)}")

    @staticmethod
    def delete_comment(comment_id: int) -> bool:
        """
        Delete a comment.

        Args:
            comment_id: ID of the comment to delete

        Returns:
            True if deletion was successful

        Raises:
            CommentNotFoundError: If comment is not found
            ValidationServiceError: If deletion fails
        """
        try:
            # Get comment
            try:
                comment = Comment.objects.get(id=comment_id)
            except Comment.DoesNotExist:
                raise CommentNotFoundError(f"Comment with ID {comment_id} not found")

            comment.delete()
            return True

        except Exception as e:
            raise ValidationServiceError(f"Failed to delete comment: {str(e)}")

    @staticmethod
    def get_comment_by_id(comment_id: int) -> Comment:
        """
        Retrieve a comment by its ID.

        Args:
            comment_id: ID of the comment to retrieve

        Returns:
            Comment instance

        Raises:
            CommentNotFoundError: If comment is not found
        """
        try:
            comment = Comment.objects.get(id=comment_id)
            return comment
        except Comment.DoesNotExist:
            raise CommentNotFoundError(f"Comment with ID {comment_id} not found")

    @staticmethod
    def get_comments_by_post(post_id: int) -> List[Comment]:
        """
        Retrieve all comments for a post.

        Args:
            post_id: ID of the post

        Returns:
            List of Comment instances

        Raises:
            PostNotFoundError: If post is not found
        """
        try:
            post = Post.objects.get(id=post_id)
            return list(Comment.objects.filter(post=post).order_by('created_at'))
        except Post.DoesNotExist:
            raise PostNotFoundError(f"Post with ID {post_id} not found")

class CategoryService:
    """Service layer for blog category operations."""

    @staticmethod
    def create_category(name: str, description: Optional[str] = None) -> Category:
        """
        Create a new category.

        Args:
            name: Category name
            description: Category description (optional)

        Returns:
            Created Category instance

        Raises:
            ValidationServiceError: If validation fails
        """
        try:
            # Validate required fields
            if not name or not name.strip():
                raise ValidationServiceError("Category name is required")

            # Create category
            category = Category.objects.create(
                name=name.strip(),
                description=description.strip() if description else None
            )

            return category

        except ValidationError as e:
            raise ValidationServiceError(str(e))
        except Exception as e:
            raise ValidationServiceError(f"Failed to create category: {str(e)}")

    @staticmethod
    def update_category(category_id: int, name: Optional[str] = None,
                       description: Optional[str] = None) -> Category:
        """
        Update an existing category.

        Args:
            category_id: ID of the category to update
            name: New name (optional)
            description: New description (optional)

        Returns:
            Updated Category instance

        Raises:
            ValidationServiceError: If validation fails
            CategoryNotFoundError: If category is not found
        """
        try:
            # Get category
            try:
                category = Category.objects.get(id=category_id)
            except Category.DoesNotExist:
                raise CategoryNotFoundError(f"Category with ID {category_id} not found")

            # Update fields if provided
            if name is not None:
                if not name.strip():
                    raise ValidationServiceError("Category name cannot be empty")
                category.name = name.strip()

            if description is not None:
                category.description = description.strip() if description else None

            category.save()
            return category

        except ValidationError as e:
            raise ValidationServiceError(str(e))
        except Exception as e:
            raise ValidationServiceError(f"Failed to update category: {str(e)}")

    @staticmethod
    def delete_category(category_id: int) -> bool:
        """
        Delete a category.

        Args:
            category_id: ID of the category to delete

        Returns:
            True if deletion was successful

        Raises:
            CategoryNotFoundError: If category is not found
            ValidationServiceError: If deletion fails
        """
        try:
            # Get category
            try:
                category = Category.objects.get(id=category_id)
            except Category.DoesNotExist:
                raise CategoryNotFoundError(f"Category with ID {category_id} not found")

            category.delete()
            return True

        except Exception as e:
            raise ValidationServiceError(f"Failed to delete category: {str(e)}")

    @staticmethod
    def get_category_by_id(category_id: int) -> Category:
        """
        Retrieve a category by its ID.

        Args:
            category_id: ID of the category to retrieve

        Returns:
            Category instance

        Raises:
            CategoryNotFoundError: If category is not found
        """
        try:
            category = Category.objects.get(id=category_id)
            return category
        except Category.DoesNotExist:
            raise CategoryNotFoundError(f"Category with ID {category_id} not found")

    @staticmethod
    def get_all_categories() -> List[Category]:
        """
        Retrieve all categories.

        Returns:
            List of Category instances
        """
        return list(Category.objects.all().order_by('name'))

class TagService:
    """Service layer for blog tag operations."""

    @staticmethod
    def create_tag(name: str, description: Optional[str] = None) -> Tag:
        """
        Create a new tag.

        Args:
            name: Tag name
            description: Tag description (optional)

        Returns:
            Created Tag instance

        Raises:
            ValidationServiceError: If validation fails
        """
        try:
            # Validate required fields
            if not name or not name.strip():
                raise ValidationServiceError("Tag name is required")

            # Create tag
            tag = Tag.objects.create(
                name=name.strip(),
                description=description.strip() if description else None
            )

            return tag

        except ValidationError as e:
            raise ValidationServiceError(str(e))
        except Exception as e:
            raise ValidationServiceError(f"Failed to create tag: {str(e)}")

    @staticmethod
    def update_tag(tag_id: int, name: Optional[str] = None,
                  description: Optional[str] = None) -> Tag:
        """
        Update an existing tag.

        Args:
            tag_id: ID of the tag to update
            name: New name (optional)
            description: New description (optional)

        Returns:
            Updated Tag instance

        Raises:
            ValidationServiceError: If validation fails
            TagNotFoundError: If tag is not found
        """
        try:
            # Get tag
            try:
                tag = Tag.objects.get(id=tag_id)
            except Tag.DoesNotExist:
                raise TagNotFoundError(f"Tag with ID {tag_id} not found")

            # Update fields if provided
            if name is not None:
                if not name.strip():
                    raise ValidationServiceError("Tag name cannot be empty")
                tag.name = name.strip()

            if description is not None:
                tag.description = description.strip() if description else None

            tag.save()
            return tag

        except ValidationServiceError as e:
            raise ValidationServiceError(str(e))
        except Exception as e:
            raise ValidationServiceError(f"Failed to update tag: {str(e)}")

    @staticmethod
    def delete_tag(tag_id: int) -> bool:
        """
        Delete a tag.

        Args:
            tag_id: ID of the tag to delete

        Returns:
            True if deletion was successful

        Raises:
            TagNotFoundError: If tag is not found
            ValidationServiceError: If deletion fails
        """
        try:
            # Get tag
            try:
                tag = Tag.objects.get(id=tag_id)
            except Tag.DoesNotExist:
                raise TagNotFoundError(f"Tag with ID {tag_id} not found")

            tag.delete()
            return True

        except Exception as e:
            raise ValidationServiceError(f"Failed to delete tag: {str(e)}")

    @staticmethod
    def get_tag_by_id(tag_id: int) -> Tag:
        """
        Retrieve a tag by its ID.

        Args:
            tag_id: ID of the tag to retrieve

        Returns:
            Tag instance

        Raises:
            TagNotFoundError: If tag is not found
        """
        try:
            tag = Tag.objects.get(id=tag_id)
            return tag
        except Tag.DoesNotExist:
            raise TagNotFoundError(f"Tag with ID {tag_id} not found")

    @staticmethod
    def get_all_tags() -> List[Tag]:
        """
        Retrieve all tags.

        Returns:
            List of Tag instances
        """
        return list(Tag.objects.all().order_by('name'))

    @staticmethod
    def get_tags_by_post(post_id: int) -> List[Tag]:
        """
        Retrieve tags associated with a post.

        Args:
            post_id: ID of the post

        Returns:
            List of Tag instances

        Raises:
            PostNotFoundError: If post is not found
        """
        try:
            post = Post.objects.get(id=post_id)
            return list(post.tags.all().order_by('name'))
        except Post.DoesNotExist:
            raise PostNotFoundError(f"Post with ID {post_id} not found")

# Export service classes
__all__ = [
    'PostService',
    'CommentService',
    'CategoryService',
    'TagService'
]