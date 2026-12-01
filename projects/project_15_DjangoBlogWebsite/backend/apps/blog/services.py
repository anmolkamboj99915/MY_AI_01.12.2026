from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone
from typing import List, Optional
from backend.apps.blog.models import BlogPost, Comment

class BlogService:
    @staticmethod
    def create_blog_post(author_id: int, title: str, content: str, published_date: Optional[timezone] = None) -> BlogPost:
        """
        Create a new blog post.

        Args:
            author_id: ID of the author
            title: Title of the blog post
            content: Content of the blog post
            published_date: Optional published date

        Returns:
            Created BlogPost instance

        Raises:
            ValidationError: If validation fails
        """
        if not title or not content:
            raise ValidationError("Title and content are required.")

        if len(title) > 200:
            raise ValidationError("Title must be less than 200 characters.")

        if len(content) < 10:
            raise ValidationError("Content must be at least 10 characters long.")

        if published_date is None:
            published_date = timezone.now()

        try:
            with transaction.atomic():
                post = BlogPost.objects.create(
                    author_id=author_id,
                    title=title,
                    content=content,
                    published_date=published_date
                )
                return post
        except Exception as e:
            raise ValidationError(f"Failed to create blog post: {str(e)}")

    @staticmethod
    def update_blog_post(post_id: int, title: Optional[str] = None, content: Optional[str] = None) -> BlogPost:
        """
        Update an existing blog post.

        Args:
            post_id: ID of the blog post to update
            title: New title (optional)
            content: New content (optional)

        Returns:
            Updated BlogPost instance

        Raises:
            ValidationError: If validation fails or post not found
        """
        try:
            post = BlogPost.objects.get(id=post_id)
        except BlogPost.DoesNotExist:
            raise ValidationError("Blog post not found.")

        if title is not None:
            if not title:
                raise ValidationError("Title cannot be empty.")
            if len(title) > 200:
                raise ValidationError("Title must be less than 200 characters.")
            post.title = title

        if content is not None:
            if not content:
                raise ValidationError("Content cannot be empty.")
            if len(content) < 10:
                raise ValidationError("Content must be at least 10 characters long.")
            post.content = content

        try:
            post.save()
            return post
        except Exception as e:
            raise ValidationError(f"Failed to update blog post: {str(e)}")

    @staticmethod
    def delete_blog_post(post_id: int) -> bool:
        """
        Delete a blog post.

        Args:
            post_id: ID of the blog post to delete

        Returns:
            True if deletion was successful

        Raises:
            ValidationError: If post not found
        """
        try:
            post = BlogPost.objects.get(id=post_id)
            post.delete()
            return True
        except BlogPost.DoesNotExist:
            raise ValidationError("Blog post not found.")
        except Exception as e:
            raise ValidationError(f"Failed to delete blog post: {str(e)}")

    @staticmethod
    def get_blog_post(post_id: int) -> Optional[BlogPost]:
        """
        Retrieve a blog post by ID.

        Args:
            post_id: ID of the blog post

        Returns:
            BlogPost instance or None if not found
        """
        try:
            return BlogPost.objects.get(id=post_id)
        except BlogPost.DoesNotExist:
            return None

    @staticmethod
    def list_blog_posts(limit: Optional[int] = None, offset: Optional[int] = None) -> List[BlogPost]:
        """
        List blog posts with optional pagination.

        Args:
            limit: Maximum number of posts to return
            offset: Number of posts to skip

        Returns:
            List of BlogPost instances
        """
        queryset = BlogPost.objects.all().order_by('-published_date')

        if limit is not None:
            queryset = queryset[:limit]

        if offset is not None:
            queryset = queryset[offset:]

        return list(queryset)

    @staticmethod
    def create_comment(author_id: int, post_id: int, content: str) -> Comment:
        """
        Create a new comment on a blog post.

        Args:
            author_id: ID of the comment author
            post_id: ID of the blog post
            content: Content of the comment

        Returns:
            Created Comment instance

        Raises:
            ValidationError: If validation fails
        """
        if not content or len(content.strip()) == 0:
            raise ValidationError("Comment content is required.")

        if len(content) > 500:
            raise ValidationError("Comment must be less than 500 characters.")

        try:
            post = BlogPost.objects.get(id=post_id)
        except BlogPost.DoesNotExist:
            raise ValidationError("Blog post not found.")

        try:
            with transaction.atomic():
                comment = Comment.objects.create(
                    author_id=author_id,
                    post=post,
                    content=content
                )
                return comment
        except Exception as e:
            raise ValidationError(f"Failed to create comment: {str(e)}")

    @staticmethod
    def delete_comment(comment_id: int) -> bool:
        """
        Delete a comment.

        Args:
            comment_id: ID of the comment to delete

        Returns:
            True if deletion was successful

        Raises:
            ValidationError: If comment not found
        """
        try:
            comment = Comment.objects.get(id=comment_id)
            comment.delete()
            return True
        except Comment.DoesNotExist:
            raise ValidationError("Comment not found.")
        except Exception as e:
            raise ValidationError(f"Failed to delete comment: {str(e)}")

    @staticmethod
    def list_comments(post_id: int) -> List[Comment]:
        """
        List comments for a specific blog post.

        Args:
            post_id: ID of the blog post

        Returns:
            List of Comment instances
        """
        try:
            post = BlogPost.objects.get(id=post_id)
            return list(post.comments.all().order_by('-created_date'))
        except BlogPost.DoesNotExist:
            return []

class BlogServiceTest:
    @staticmethod
    def test_create_blog_post():
        """Test creating a valid blog post."""
        try:
            post = BlogService.create_blog_post(
                author_id=1,
                title="Test Post",
                content="This is a test post content."
            )
            assert post.id is not None
            assert post.title == "Test Post"
            assert post.content == "This is a test post content."
            print("✓ test_create_blog_post passed")
        except Exception as e:
            print(f"✗ test_create_blog_post failed: {str(e)}")

    @staticmethod
    def test_create_blog_post_validation():
        """Test validation when creating a blog post."""
        # Test empty title
        try:
            BlogService.create_blog_post(author_id=1, title="", content="Valid content")
            print("✗ test_create_blog_post_validation (empty title) failed: Expected ValidationError")
        except ValidationError:
            print("✓ test_create_blog_post_validation (empty title) passed")

        # Test empty content
        try:
            BlogService.create_blog_post(author_id=1, title="Valid title", content="")
            print("✗ test_create_blog_post_validation (empty content) failed: Expected ValidationError")
        except ValidationError:
            print("✓ test_create_blog_post_validation (empty content) passed")

        # Test short content
        try:
            BlogService.create_blog_post(author_id=1, title="Valid title", content="Hi")
            print("✗ test_create_blog_post_validation (short content) failed: Expected ValidationError")
        except ValidationError:
            print("✓ test_create_blog_post_validation (short content) passed")

    @staticmethod
    def test_update_blog_post():
        """Test updating a blog post."""
        # Create a post first
        post = BlogService.create_blog_post(
            author_id=1,
            title="Original Title",
            content="Original content"
        )

        try:
            updated_post = BlogService.update_blog_post(
                post_id=post.id,
                title="Updated Title",
                content="Updated content"
            )
            assert updated_post.title == "Updated Title"
            assert updated_post.content == "Updated content"
            print("✓ test_update_blog_post passed")
        except Exception as e:
            print(f"✗ test_update_blog_post failed: {str(e)}")

    @staticmethod
    def test_delete_blog_post():
        """Test deleting a blog post."""
        # Create a post first
        post = BlogService.create_blog_post(
            author_id=1,
            title="Post to delete",
            content="Content to delete"
        )

        try:
            result = BlogService.delete_blog_post(post.id)
            assert result is True

            # Verify it's deleted
            deleted_post = BlogService.get_blog_post(post.id)
            assert deleted_post is None
            print("✓ test_delete_blog_post passed")
        except Exception as e:
            print(f"✗ test_delete_blog_post failed: {str(e)}")

    @staticmethod
    def test_create_comment():
        """Test creating a comment."""
        # Create a post first
        post = BlogService.create_blog_post(
            author_id=1,
            title="Post for comments",
            content="Content for comments"
        )

        try:
            comment = BlogService.create_comment(
                author_id=2,
                post_id=post.id,
                content="This is a test comment"
            )
            assert comment.id is not None
            assert comment.content == "This is a test comment"
            assert comment.post.id == post.id
            print("✓ test_create_comment passed")
        except Exception as e:
            print(f"✗ test_create_comment failed: {str(e)}")

    @staticmethod
    def test_list_blog_posts():
        """Test listing blog posts."""
        # Create some posts
        BlogService.create_blog_post(author_id=1, title="Post 1", content="Content 1")
        BlogService.create_blog_post(author_id=1, title="Post 2", content="Content 2")

        try:
            posts = BlogService.list_blog_posts(limit=1)
            assert len(posts) == 1
            assert posts[0].title in ["Post 1", "Post 2"]
            print("✓ test_list_blog_posts passed")
        except Exception as e:
            print(f"✗ test_list_blog_posts failed: {str(e)}")

    @staticmethod
    def run_all_tests():
        """Run all tests."""
        print("Running BlogService tests...")
        BlogServiceTest.test_create_blog_post()
        BlogServiceTest.test_create_blog_post_validation()
        BlogServiceTest.test_update_blog_post()
        BlogServiceTest.test_delete_blog_post()
        BlogServiceTest.test_create_comment()
        BlogServiceTest.test_list_blog_posts()
        print("All tests completed.")