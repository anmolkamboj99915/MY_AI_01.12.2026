from django.test import TestCase
from django.core.exceptions import ValidationError
from django.utils import timezone
from blog.models import Post, Comment

class PostModelTest(TestCase):
    def setUp(self):
        self.post = Post.objects.create(
            title="Test Post",
            content="This is a test post content.",
            author="Test Author",
            published_date=timezone.now()
        )

    def test_post_creation(self):
        self.assertTrue(isinstance(self.post, Post))
        self.assertEqual(self.post.__str__(), self.post.title)

    def test_post_title_max_length(self):
        max_length = self.post._meta.get_field('title').max_length
        self.assertEqual(max_length, 200)

    def test_post_content_cannot_be_blank(self):
        with self.assertRaises(ValidationError):
            post = Post(title="Test", content="", author="Test Author")
            post.full_clean()

    def test_post_published_date_auto_now_add(self):
        self.assertIsNotNone(self.post.published_date)

class CommentModelTest(TestCase):
    def setUp(self):
        self.post = Post.objects.create(
            title="Test Post",
            content="This is a test post content.",
            author="Test Author",
            published_date=timezone.now()
        )
        self.comment = Comment.objects.create(
            post=self.post,
            author="Comment Author",
            text="This is a test comment."
        )

    def test_comment_creation(self):
        self.assertTrue(isinstance(self.comment, Comment))
        self.assertEqual(self.comment.__str__(), f"Comment by {self.comment.author} on {self.comment.post}")

    def test_comment_text_cannot_be_blank(self):
        with self.assertRaises(ValidationError):
            comment = Comment(post=self.post, author="Test", text="")
            comment.full_clean()

    def test_comment_post_relationship(self):
        self.assertEqual(self.comment.post, self.post)