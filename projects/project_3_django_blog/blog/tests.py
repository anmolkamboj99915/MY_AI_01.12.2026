from django.test import TestCase
from django.urls import reverse
from .models import Post

class PostModelTest(TestCase):
    def setUp(self):
        self.post = Post.objects.create(
            title='Test Post',
            slug='test-post',
            content='Test content',
            status='published'
        )

    def test_post_creation(self):
        self.assertTrue(isinstance(self.post, Post))
        self.assertEqual(self.post.__str__(), self.post.title)

    def test_post_slug_generation(self):
        self.assertEqual(self.post.slug, 'test-post')

    def test_post_status(self):
        self.assertEqual(self.post.status, 'published')

    def test_post_content(self):
        self.assertEqual(self.post.content, 'Test content')

class PostViewsTest(TestCase):
    def setUp(self):
        self.post = Post.objects.create(
            title='Test Post',
            slug='test-post',
            content='Test content',
            status='published'
        )

    def test_index_view(self):
        response = self.client.get(reverse('blog:index'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.post.title)

    def test_post_detail_view(self):
        response = self.client.get(reverse('blog:post_detail', args=[self.post.slug]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.post.title)
        self.assertContains(response, self.post.content)

    def test_post_list_view(self):
        response = self.client.get(reverse('blog:post_list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.post.title)

class PostFormTest(TestCase):
    def test_valid_form(self):
        form_data = {
            'title': 'New Post',
            'slug': 'new-post',
            'content': 'New content',
            'status': 'published'
        }
        response = self.client.post(reverse('blog:post_form'), data=form_data)
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Post.objects.filter(title='New Post').exists())

    def test_invalid_form(self):
        form_data = {
            'title': '',
            'slug': '',
            'content': '',
            'status': ''
        }
        response = self.client.post(reverse('blog:post_form'), data=form_data)
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Post.objects.filter(title='').exists())