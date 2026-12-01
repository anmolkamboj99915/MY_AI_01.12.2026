from django.test import TestCase
from django.core.exceptions import ValidationError
from blog.models import Post, Comment
from django.contrib.auth import get_user_model

User = get_user_model()

class PostModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.post = Post.objects.create(
            title='Test Post',
            content='This is a test post content.',
            author=self.user
        )

    def test_post_creation(self):
        self.assertEqual(self.post.title, 'Test Post')
        self.assertEqual(self.post.content, 'This is a test post content.')
        self.assertEqual(self.post.author.username, 'testuser')
        self.assertTrue(self.post.published_date)

    def test_post_str_method(self):
        self.assertEqual(str(self.post), f"Post: {self.post.title} by {self.post.author.username}")

    def test_post_title_max_length(self):
        max_length = self.post._meta.get_field('title').max_length
        self.assertEqual(max_length, 200)

    def test_post_content_cannot_be_empty(self):
        with self.assertRaises(ValidationError):
            post = Post(
                title='Empty Content Post',
                content='',
                author=self.user
            )
            post.full_clean()

    def test_post_title_cannot_be_empty(self):
        with self.assertRaises(ValidationError):
            post = Post(
                title='',
                content='Some content',
                author=self.user
            )
            post.full_clean()

class CommentModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.post = Post.objects.create(
            title='Test Post',
            content='This is a test post content.',
            author=self.user
        )
        self.comment = Comment.objects.create(
            post=self.post,
            author=self.user,
            content='This is a test comment.'
        )

    def test_comment_creation(self):
        self.assertEqual(self.comment.content, 'This is a test comment.')
        self.assertEqual(self.comment.post.title, 'Test Post')
        self.assertEqual(self.comment.author.username, 'testuser')

    def test_comment_str_method(self):
        self.assertEqual(str(self.comment), f"Comment by {self.comment.author.username} on {self.comment.post.title}")

    def test_comment_content_cannot_be_empty(self):
        with self.assertRaises(ValidationError):
            comment = Comment(
                post=self.post,
                author=self.user,
                content=''
            )
            comment.full_clean()

    def test_comment_post_relationship(self):
        self.assertEqual(self.comment.post, self.post)
        self.assertIn(self.comment, self.post.comments.all())

    def test_comment_author_relationship(self):
        self.assertEqual(self.comment.author, self.user)