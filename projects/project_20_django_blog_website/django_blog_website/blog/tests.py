from django.test import TestCase
from django.urls import reverse
from .models import Post, Comment
from django.contrib.auth.models import User

class PostModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )
        self.post = Post.objects.create(
            title='Test Post',
            content='This is a test post content.',
            author=self.user
        )

    def test_post_creation(self):
        self.assertTrue(isinstance(self.post, Post))
        self.assertEqual(self.post.__str__(), self.post.title)

    def test_post_content(self):
        self.assertEqual(f'{self.post.content}', 'This is a test post content.')
        self.assertEqual(f'{self.post.author}', 'testuser')

class CommentModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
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
            text='This is a test comment.'
        )

    def test_comment_creation(self):
        self.assertTrue(isinstance(self.comment, Comment))
        self.assertEqual(self.comment.__str__(), f'Comment by {self.user.username} on {self.post.title}')

    def test_comment_content(self):
        self.assertEqual(f'{self.comment.text}', 'This is a test comment.')
        self.assertEqual(f'{self.comment.author}', 'testuser')
        self.assertEqual(f'{self.comment.post}', 'Test Post')

class PostViewTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )
        self.post = Post.objects.create(
            title='Test Post',
            content='This is a test post content.',
            author=self.user
        )

    def test_post_list_view(self):
        response = self.client.get(reverse('post_list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Test Post')

    def test_post_detail_view(self):
        response = self.client.get(reverse('post_detail', args=[self.post.id]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'This is a test post content.')

    def test_post_create_view(self):
        self.client.login(username='testuser', password='testpass123')
        response = self.client.post(reverse('post_create'), {
            'title': 'New Post',
            'content': 'New content for the post.'
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Post.objects.filter(title='New Post').exists())

    def test_post_update_view(self):
        self.client.login(username='testuser', password='testpass123')
        response = self.client.post(reverse('post_update', args=[self.post.id]), {
            'title': 'Updated Post',
            'content': 'Updated content for the post.'
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Post.objects.filter(title='Updated Post').exists())

    def test_post_delete_view(self):
        self.client.login(username='testuser', password='testpass123')
        response = self.client.post(reverse('post_delete', args=[self.post.id]))
        self.assertEqual(response.status_code, 302)
        self.assertFalse(Post.objects.filter(title='Test Post').exists())

class CommentViewTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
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
            text='This is a test comment.'
        )

    def test_comment_create_view(self):
        self.client.login(username='testuser', password='testpass123')
        response = self.client.post(reverse('comment_create', args=[self.post.id]), {
            'text': 'New comment.'
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Comment.objects.filter(text='New comment.').exists())

    def test_comment_delete_view(self):
        self.client.login(username='testuser', password='testpass123')
        response = self.client.post(reverse('comment_delete', args=[self.comment.id]))
        self.assertEqual(response.status_code, 302)
        self.assertFalse(Comment.objects.filter(text='This is a test comment.').exists())