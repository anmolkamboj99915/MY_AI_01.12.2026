from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from blog.models import Post, Comment
from rest_framework.authtoken.models import Token
from rest_framework import status
import json

class PostViewTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )
        self.token = Token.objects.create(user=self.user)
        self.post = Post.objects.create(
            title='Test Post',
            content='This is a test post',
            author=self.user
        )
        self.comment = Comment.objects.create(
            post=self.post,
            author=self.user,
            content='Test comment'
        )

    def test_get_all_posts(self):
        response = self.client.get(reverse('post-list'))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.json()), 1)

    def test_get_single_post(self):
        response = self.client.get(reverse('post-detail', kwargs={'pk': self.post.pk}))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.json()['title'], 'Test Post')

    def test_create_post_authenticated(self):
        self.client.credentials(HTTP_AUTHORIZATION=f'Token {self.token.key}')
        data = {
            'title': 'New Post',
            'content': 'New content'
        }
        response = self.client.post(
            reverse('post-list'),
            data=json.dumps(data),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Post.objects.count(), 2)

    def test_create_post_unauthenticated(self):
        data = {
            'title': 'New Post',
            'content': 'New content'
        }
        response = self.client.post(
            reverse('post-list'),
            data=json.dumps(data),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_update_post_authenticated(self):
        self.client.credentials(HTTP_AUTHORIZATION=f'Token {self.token.key}')
        data = {
            'title': 'Updated Post',
            'content': 'Updated content'
        }
        response = self.client.put(
            reverse('post-detail', kwargs={'pk': self.post.pk}),
            data=json.dumps(data),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.post.refresh_from_db()
        self.assertEqual(self.post.title, 'Updated Post')

    def test_update_post_unauthenticated(self):
        data = {
            'title': 'Updated Post',
            'content': 'Updated content'
        }
        response = self.client.put(
            reverse('post-detail', kwargs={'pk': self.post.pk}),
            data=json.dumps(data),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_delete_post_authenticated(self):
        self.client.credentials(HTTP_AUTHORIZATION=f'Token {self.token.key}')
        response = self.client.delete(
            reverse('post-detail', kwargs={'pk': self.post.pk})
        )
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Post.objects.count(), 0)

    def test_delete_post_unauthenticated(self):
        response = self.client.delete(
            reverse('post-detail', kwargs={'pk': self.post.pk})
        )
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

class CommentViewTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )
        self.token = Token.objects.create(user=self.user)
        self.post = Post.objects.create(
            title='Test Post',
            content='This is a test post',
            author=self.user
        )
        self.comment = Comment.objects.create(
            post=self.post,
            author=self.user,
            content='Test comment'
        )

    def test_get_post_comments(self):
        response = self.client.get(
            reverse('comment-list', kwargs={'post_id': self.post.pk})
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.json()), 1)

    def test_create_comment_authenticated(self):
        self.client.credentials(HTTP_AUTHORIZATION=f'Token {self.token.key}')
        data = {
            'content': 'New comment'
        }
        response = self.client.post(
            reverse('comment-list', kwargs={'post_id': self.post.pk}),
            data=json.dumps(data),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Comment.objects.count(), 2)

    def test_create_comment_unauthenticated(self):
        data = {
            'content': 'New comment'
        }
        response = self.client.post(
            reverse('comment-list', kwargs={'post_id': self.post.pk}),
            data=json.dumps(data),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_delete_comment_authenticated(self):
        self.client.credentials(HTTP_AUTHORIZATION=f'Token {self.token.key}')
        response = self.client.delete(
            reverse('comment-detail', kwargs={'post_id': self.post.pk, 'pk': self.comment.pk})
        )
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Comment.objects.count(), 0)

    def test_delete_comment_unauthenticated(self):
        response = self.client.delete(
            reverse('comment-detail', kwargs={'post_id': self.post.pk, 'pk': self.comment.pk})
        )
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)