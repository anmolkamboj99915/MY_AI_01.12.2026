from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User
from blog.models import Post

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
        self.assertEqual(self.post.get_absolute_url(), f'/post/{self.post.id}/')

    def test_post_content(self):
        self.assertEqual(f'{self.post.content}', 'This is a test post content.')

class PostViewsTest(TestCase):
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

class PostFormTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )

    def test_post_form_valid(self):
        form_data = {
            'title': 'New Post',
            'content': 'This is new post content.',
            'author': self.user.id
        }
        response = self.client.post(reverse('post_create'), data=form_data)
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Post.objects.filter(title='New Post').exists())

    def test_post_form_invalid(self):
        form_data = {
            'title': '',
            'content': '',
            'author': self.user.id
        }
        response = self.client.post(reverse('post_create'), data=form_data)
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Post.objects.filter(title='').exists())