from django.test import TestCase
from django.contrib.auth import get_user_model
from blog.models import Post, Comment
from blog.services import PostService, CommentService
from django.core.exceptions import ValidationError
from django.utils import timezone

User = get_user_model()

class PostServiceTestCase(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.post_service = PostService()
        self.post_data = {
            'title': 'Test Post',
            'content': 'This is a test post content.',
            'author': self.user,
            'published_date': timezone.now()
        }

    def test_create_post_success(self):
        post = self.post_service.create_post(self.post_data)
        self.assertEqual(post.title, self.post_data['title'])
        self.assertEqual(post.content, self.post_data['content'])
        self.assertEqual(post.author, self.user)
        self.assertTrue(post.published_date is not None)

    def test_create_post_validation_error(self):
        invalid_data = self.post_data.copy()
        invalid_data['title'] = ''
        with self.assertRaises(ValidationError):
            self.post_service.create_post(invalid_data)

    def test_get_post_by_id_success(self):
        post = self.post_service.create_post(self.post_data)
        retrieved_post = self.post_service.get_post_by_id(post.id)
        self.assertEqual(retrieved_post.id, post.id)

    def test_get_post_by_id_not_found(self):
        with self.assertRaises(Post.DoesNotExist):
            self.post_service.get_post_by_id(999)

    def test_update_post_success(self):
        post = self.post_service.create_post(self.post_data)
        update_data = {'title': 'Updated Title', 'content': 'Updated content'}
        updated_post = self.post_service.update_post(post.id, update_data)
        self.assertEqual(updated_post.title, update_data['title'])
        self.assertEqual(updated_post.content, update_data['content'])

    def test_delete_post_success(self):
        post = self.post_service.create_post(self.post_data)
        self.post_service.delete_post(post.id)
        with self.assertRaises(Post.DoesNotExist):
            self.post_service.get_post_by_id(post.id)

    def test_list_posts(self):
        self.post_service.create_post(self.post_data)
        posts = self.post_service.list_posts()
        self.assertEqual(len(posts), 1)
        self.assertEqual(posts[0].title, self.post_data['title'])

class CommentServiceTestCase(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.post = Post.objects.create(
            title='Test Post',
            content='Test content',
            author=self.user,
            published_date=timezone.now()
        )
        self.comment_service = CommentService()
        self.comment_data = {
            'content': 'This is a test comment.',
            'author': self.user,
            'post': self.post
        }

    def test_create_comment_success(self):
        comment = self.comment_service.create_comment(self.comment_data)
        self.assertEqual(comment.content, self.comment_data['content'])
        self.assertEqual(comment.author, self.user)
        self.assertEqual(comment.post, self.post)

    def test_create_comment_validation_error(self):
        invalid_data = self.comment_data.copy()
        invalid_data['content'] = ''
        with self.assertRaises(ValidationError):
            self.comment_service.create_comment(invalid_data)

    def test_get_comment_by_id_success(self):
        comment = self.comment_service.create_comment(self.comment_data)
        retrieved_comment = self.comment_service.get_comment_by_id(comment.id)
        self.assertEqual(retrieved_comment.id, comment.id)

    def test_get_comment_by_id_not_found(self):
        with self.assertRaises(Comment.DoesNotExist):
            self.comment_service.get_comment_by_id(999)

    def test_update_comment_success(self):
        comment = self.comment_service.create_comment(self.comment_data)
        update_data = {'content': 'Updated comment content'}
        updated_comment = self.comment_service.update_comment(comment.id, update_data)
        self.assertEqual(updated_comment.content, update_data['content'])

    def test_delete_comment_success(self):
        comment = self.comment_service.create_comment(self.comment_data)
        self.comment_service.delete_comment(comment.id)
        with self.assertRaises(Comment.DoesNotExist):
            self.comment_service.get_comment_by_id(comment.id)

    def test_list_comments_by_post(self):
        self.comment_service.create_comment(self.comment_data)
        comments = self.comment_service.list_comments_by_post(self.post.id)
        self.assertEqual(len(comments), 1)
        self.assertEqual(comments[0].content, self.comment_data['content'])