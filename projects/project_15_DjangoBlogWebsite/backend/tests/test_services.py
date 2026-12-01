import os
import django
from django.conf import settings
from django.test import TestCase
from django.contrib.auth import get_user_model

# Configure Django settings if not already configured
if not settings.configured:
    settings.configure(
        INSTALLED_APPS=[
            'django.contrib.contenttypes',
            'django.contrib.auth',
            'backend',
        ],
        DATABASES={
            'default': {
                'ENGINE': 'django.db.backends.sqlite3',
                'NAME': ':memory:',
            }
        },
        SECRET_KEY='test-secret-key',
    )
    django.setup()

from backend.models import Post, Comment
from backend.services import post_service, comment_service, user_service

User = get_user_model()

class PostServiceTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.post = Post.objects.create(
            title='Test Post',
            content='Test content',
            author=self.user
        )

    def test_create_post(self):
        new_post = post_service.create_post(
            title='New Post',
            content='New content',
            author=self.user
        )
        self.assertEqual(new_post.title, 'New Post')
        self.assertEqual(new_post.author, self.user)

    def test_get_post_by_id(self):
        retrieved_post = post_service.get_post_by_id(self.post.id)
        self.assertEqual(retrieved_post.id, self.post.id)

    def test_update_post(self):
        updated_post = post_service.update_post(
            post_id=self.post.id,
            title='Updated Title',
            content='Updated content'
        )
        self.assertEqual(updated_post.title, 'Updated Title')
        self.assertEqual(updated_post.content, 'Updated content')

    def test_delete_post(self):
        post_service.delete_post(self.post.id)
        with self.assertRaises(Post.DoesNotExist):
            Post.objects.get(id=self.post.id)

    def test_list_posts(self):
        posts = post_service.list_posts()
        self.assertIn(self.post, posts)

class CommentServiceTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.post = Post.objects.create(
            title='Test Post',
            content='Test content',
            author=self.user
        )
        self.comment = Comment.objects.create(
            post=self.post,
            author=self.user,
            content='Test comment'
        )

    def test_create_comment(self):
        new_comment = comment_service.create_comment(
            post=self.post,
            author=self.user,
            content='New comment'
        )
        self.assertEqual(new_comment.content, 'New comment')
        self.assertEqual(new_comment.post, self.post)

    def test_get_comment_by_id(self):
        retrieved_comment = comment_service.get_comment_by_id(self.comment.id)
        self.assertEqual(retrieved_comment.id, self.comment.id)

    def test_update_comment(self):
        updated_comment = comment_service.update_comment(
            comment_id=self.comment.id,
            content='Updated comment'
        )
        self.assertEqual(updated_comment.content, 'Updated comment')

    def test_delete_comment(self):
        comment_service.delete_comment(self.comment.id)
        with self.assertRaises(Comment.DoesNotExist):
            Comment.objects.get(id=self.comment.id)

    def test_list_comments_by_post(self):
        comments = comment_service.list_comments_by_post(self.post.id)
        self.assertIn(self.comment, comments)

class UserServiceTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )

    def test_create_user(self):
        new_user = user_service.create_user(
            username='newuser',
            email='new@example.com',
            password='newpass123'
        )
        self.assertEqual(new_user.username, 'newuser')
        self.assertTrue(new_user.check_password('newpass123'))

    def test_get_user_by_id(self):
        retrieved_user = user_service.get_user_by_id(self.user.id)
        self.assertEqual(retrieved_user.id, self.user.id)

    def test_update_user(self):
        updated_user = user_service.update_user(
            user_id=self.user.id,
            username='updateduser',
            email='updated@example.com'
        )
        self.assertEqual(updated_user.username, 'updateduser')
        self.assertEqual(updated_user.email, 'updated@example.com')

    def test_delete_user(self):
        user_service.delete_user(self.user.id)
        with self.assertRaises(User.DoesNotExist):
            User.objects.get(id=self.user.id)

    def test_authenticate_user(self):
        authenticated_user = user_service.authenticate_user(
            username='testuser',
            password='testpass123'
        )
        self.assertEqual(authenticated_user.username, 'testuser')