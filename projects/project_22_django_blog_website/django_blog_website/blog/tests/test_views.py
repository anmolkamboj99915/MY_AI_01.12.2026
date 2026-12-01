from django.test import TestCase, Client
from django.urls import reverse
from blog.models import Post, Comment
from django.contrib.auth.models import User

class BlogViewTests(TestCase):
    def setUp(self):
        self.client = Client()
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
            content='This is a test comment.'
        )

    def test_post_list_view(self):
        response = self.client.get(reverse('blog:post_list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Test Post')

    def test_post_detail_view(self):
        response = self.client.get(reverse('blog:post_detail', args=[self.post.id]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Test Post')
        self.assertContains(response, 'This is a test post content.')

    def test_post_create_view(self):
        self.client.login(username='testuser', password='testpass123')
        response = self.client.post(reverse('blog:post_create'), {
            'title': 'New Post',
            'content': 'New post content.'
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Post.objects.filter(title='New Post').exists())

    def test_post_update_view(self):
        self.client.login(username='testuser', password='testpass123')
        response = self.client.post(reverse('blog:post_update', args=[self.post.id]), {
            'title': 'Updated Post',
            'content': 'Updated content.'
        })
        self.assertEqual(response.status_code, 302)
        self.post.refresh_from_db()
        self.assertEqual(self.post.title, 'Updated Post')

    def test_post_delete_view(self):
        self.client.login(username='testuser', password='testpass123')
        response = self.client.post(reverse('blog:post_delete', args=[self.post.id]))
        self.assertEqual(response.status_code, 302)
        self.assertFalse(Post.objects.filter(id=self.post.id).exists())

    def test_comment_create_view(self):
        self.client.login(username='testuser', password='testpass123')
        response = self.client.post(reverse('blog:comment_create', args=[self.post.id]), {
            'content': 'New comment.'
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Comment.objects.filter(content='New comment.').exists())

    def test_comment_delete_view(self):
        self.client.login(username='testuser', password='testpass123')
        response = self.client.post(reverse('blog:comment_delete', args=[self.comment.id]))
        self.assertEqual(response.status_code, 302)
        self.assertFalse(Comment.objects.filter(id=self.comment.id).exists())