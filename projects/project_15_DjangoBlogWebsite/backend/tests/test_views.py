import pytest
from django.urls import reverse
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from rest_framework import status
from blog.models import Post, Comment

User = get_user_model()

@pytest.fixture
def api_client():
    return APIClient()

@pytest.fixture
def user():
    return User.objects.create_user(
        username='testuser',
        email='test@example.com',
        password='testpass123'
    )

@pytest.fixture
def auth_client(api_client, user):
    api_client.force_authenticate(user=user)
    return api_client

@pytest.fixture
def post(user):
    return Post.objects.create(
        title='Test Post',
        content='This is a test post content.',
        author=user
    )

@pytest.fixture
def comment(user, post):
    return Comment.objects.create(
        content='This is a test comment',
        author=user,
        post=post
    )

class TestPostViews:
    def test_get_all_posts(self, api_client, post):
        url = reverse('post-list')
        response = api_client.get(url)
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 1

    def test_get_single_post(self, api_client, post):
        url = reverse('post-detail', kwargs={'pk': post.pk})
        response = api_client.get(url)
        assert response.status_code == status.HTTP_200_OK
        assert response.data['title'] == post.title

    def test_create_post_unauthenticated(self, api_client):
        url = reverse('post-list')
        data = {'title': 'New Post', 'content': 'Content here'}
        response = api_client.post(url, data)
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_create_post_authenticated(self, auth_client, user):
        url = reverse('post-list')
        data = {'title': 'New Post', 'content': 'Content here'}
        response = auth_client.post(url, data)
        assert response.status_code == status.HTTP_201_CREATED
        assert Post.objects.count() == 1

    def test_update_post_authenticated(self, auth_client, post):
        url = reverse('post-detail', kwargs={'pk': post.pk})
        data = {'title': 'Updated Title', 'content': 'Updated content'}
        response = auth_client.put(url, data)
        assert response.status_code == status.HTTP_200_OK
        post.refresh_from_db()
        assert post.title == 'Updated Title'

    def test_update_post_unauthenticated(self, api_client, post):
        url = reverse('post-detail', kwargs={'pk': post.pk})
        data = {'title': 'Updated Title', 'content': 'Updated content'}
        response = api_client.put(url, data)
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_delete_post_authenticated(self, auth_client, post):
        url = reverse('post-detail', kwargs={'pk': post.pk})
        response = auth_client.delete(url)
        assert response.status_code == status.HTTP_204_NO_CONTENT
        assert Post.objects.count() == 0

    def test_delete_post_unauthenticated(self, api_client, post):
        url = reverse('post-detail', kwargs={'pk': post.pk})
        response = api_client.delete(url)
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

class TestCommentViews:
    def test_get_comments_for_post(self, api_client, post, comment):
        url = reverse('comment-list', kwargs={'post_pk': post.pk})
        response = api_client.get(url)
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 1

    def test_create_comment_unauthenticated(self, api_client, post):
        url = reverse('comment-list', kwargs={'post_pk': post.pk})
        data = {'content': 'New comment'}
        response = api_client.post(url, data)
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_create_comment_authenticated(self, auth_client, post):
        url = reverse('comment-list', kwargs={'post_pk': post.pk})
        data = {'content': 'New comment'}
        response = auth_client.post(url, data)
        assert response.status_code == status.HTTP_201_CREATED
        assert Comment.objects.count() == 1

    def test_delete_comment_authenticated(self, auth_client, comment):
        url = reverse('comment-detail', kwargs={'post_pk': comment.post.pk, 'pk': comment.pk})
        response = auth_client.delete(url)
        assert response.status_code == status.HTTP_204_NO_CONTENT
        assert Comment.objects.count() == 0

    def test_delete_comment_unauthenticated(self, api_client, comment):
        url = reverse('comment-detail', kwargs={'post_pk': comment.post.pk, 'pk': comment.pk})
        response = api_client.delete(url)
        assert response.status_code == status.HTTP_401_UNAUTHORIZED