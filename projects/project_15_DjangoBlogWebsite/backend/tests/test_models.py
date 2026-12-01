from django.test import TestCase
from django.core.exceptions import ValidationError
from backend.models import Post, Comment, Category
from django.contrib.auth import get_user_model

User = get_user_model()

class PostModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.category = Category.objects.create(
            name='Test Category',
            slug='test-category'
        )
        self.post = Post.objects.create(
            title='Test Post',
            content='This is a test post content.',
            author=self.user,
            category=self.category
        )

    def test_post_creation(self):
        self.assertEqual(self.post.title, 'Test Post')
        self.assertEqual(self.post.content, 'This is a test post content.')
        self.assertEqual(self.post.author.username, 'testuser')
        self.assertEqual(self.post.category.name, 'Test Category')
        self.assertTrue(self.post.slug)

    def test_post_str_representation(self):
        self.assertEqual(str(self.post), 'Test Post')

    def test_post_slug_unique(self):
        with self.assertRaises(ValidationError):
            Post.objects.create(
                title='Test Post',
                content='Duplicate slug test.',
                author=self.user,
                category=self.category
            )

    def test_post_publish_date_auto_now_add(self):
        self.assertIsNotNone(self.post.created_at)
        self.assertIsNotNone(self.post.updated_at)

class CommentModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='commentuser',
            email='comment@example.com',
            password='commentpass123'
        )
        self.category = Category.objects.create(
            name='Comment Category',
            slug='comment-category'
        )
        self.post = Post.objects.create(
            title='Comment Test Post',
            content='Post for comment testing.',
            author=self.user,
            category=self.category
        )
        self.comment = Comment.objects.create(
            post=self.post,
            author=self.user,
            content='This is a test comment.'
        )

    def test_comment_creation(self):
        self.assertEqual(self.comment.content, 'This is a test comment.')
        self.assertEqual(self.comment.author.username, 'commentuser')
        self.assertEqual(self.comment.post.title, 'Comment Test Post')

    def test_comment_str_representation(self):
        self.assertEqual(str(self.comment), f'Comment by commentuser on Comment Test Post')

    def test_comment_without_content_raises_error(self):
        with self.assertRaises(ValidationError):
            Comment.objects.create(
                post=self.post,
                author=self.user,
                content=''
            )

class CategoryModelTest(TestCase):
    def setUp(self):
        self.category = Category.objects.create(
            name='Tech',
            slug='tech'
        )

    def test_category_creation(self):
        self.assertEqual(self.category.name, 'Tech')
        self.assertEqual(self.category.slug, 'tech')

    def test_category_str_representation(self):
        self.assertEqual(str(self.category), 'Tech')

    def test_category_slug_unique(self):
        with self.assertRaises(ValidationError):
            Category.objects.create(
                name='Tech',
                slug='tech'
            )

    def test_category_name_max_length(self):
        long_name = 'A' * 100
        with self.assertRaises(ValidationError):
            Category.objects.create(
                name=long_name,
                slug='long-name'
            )