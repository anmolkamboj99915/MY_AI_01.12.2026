"""
Django Blog Website Architecture Documentation

This document outlines the architecture of a simple Django blog website with models and views.
The project follows a modular structure with clear separation of concerns.
"""

# Project Structure
"""
fallback_project/
├── ai_ml/                  # Machine learning components (if any)
├── api/                    # API endpoints and serializers
├── authentication/         # Authentication system
├── config/                 # Django project settings and configuration
├── database/               # Database models and migrations
├── docs/                   # Documentation
│   └── architecture.md     # This file
├── testing/                # Unit tests and test cases
└── web/                    # Web application views and templates
"""

# Core Components

## 1. Database Models (database/models.py)
"""
Models represent the data structure of the blog application.
"""

from django.db import models
from django.contrib.auth.models import User
from django.urls import reverse

class Category(models.Model):
    """Category model for blog posts."""
    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)

    class Meta:
        verbose_name_plural = "Categories"

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse('category_detail', args=[self.slug])

class Post(models.Model):
    """Post model representing blog entries."""
    STATUS_CHOICES = (
        ('draft', 'Draft'),
        ('published', 'Published'),
    )

    title = models.CharField(max_length=200)
    slug = models.SlugField(unique_for_date='publish_date')
    author = models.ForeignKey(User, on_delete=models.CASCADE)
    content = models.TextField()
    publish_date = models.DateTimeField(auto_now_add=True)
    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='draft')
    categories = models.ManyToManyField(Category, related_name='posts')

    class Meta:
        ordering = ('-publish_date',)

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse('post_detail', args=[
            self.publish_date.year,
            self.publish_date.month,
            self.publish_date.day,
            self.slug
        ])

class Comment(models.Model):
    """Comment model for blog posts."""
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='comments')
    name = models.CharField(max_length=80)
    email = models.EmailField()
    body = models.TextField()
    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)
    active = models.BooleanField(default=True)

    class Meta:
        ordering = ('created',)

    def __str__(self):
        return f'Comment by {self.name} on {self.post}'

## 2. Views (web/views.py)
"""
Views handle the business logic and HTTP requests/responses.
"""

from django.shortcuts import render, get_object_or_404
from django.views.generic import ListView, DetailView
from django.views.generic.edit import CreateView, UpdateView, DeleteView
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.urls import reverse_lazy
from django.contrib.auth.decorators import login_required
from .models import Post, Category, Comment
from .forms import CommentForm

class PostListView(ListView):
    """View for listing all published posts."""
    model = Post
    template_name = 'web/post_list.html'
    context_object_name = 'posts'
    paginate_by = 10

    def get_queryset(self):
        return Post.objects.filter(status='published')

class PostDetailView(DetailView):
    """View for displaying a single post with its comments."""
    model = Post
    template_name = 'web/post_detail.html'
    context_object_name = 'post'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        post = self.get_object()
        context['comments'] = post.comments.filter(active=True)
        context['comment_form'] = CommentForm()
        return context

class PostCreateView(LoginRequiredMixin, CreateView):
    """View for creating a new post (login required)."""
    model = Post
    fields = ['title', 'content', 'categories']
    template_name = 'web/post_form.html'

    def form_valid(self, form):
        form.instance.author = self.request.user
        return super().form_valid(form)

class PostUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    """View for updating a post (login required, author only)."""
    model = Post
    fields = ['title', 'content', 'status', 'categories']
    template_name = 'web/post_form.html'

    def test_func(self):
        post = self.get_object()
        return self.request.user == post.author

    def form_valid(self, form):
        form.instance.author = self.request.user
        return super().form_valid(form)

class PostDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    """View for deleting a post (login required, author only)."""
    model = Post
    template_name = 'web/post_confirm_delete.html'
    success_url = reverse_lazy('post_list')

    def test_func(self):
        post = self.get_object()
        return self.request.user == post.author

@login_required
def add_comment(request, year, month, day, slug):
    """View for adding a comment to a post."""
    post = get_object_or_404(Post,
                             slug=slug,
                             publish_date__year=year,
                             publish_date__month=month,
                             publish_date__day=day)

    if request.method == 'POST':
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.post = post
            comment.save()
            return redirect(post.get_absolute_url())
    else:
        form = CommentForm()

    return render(request, 'web/add_comment.html', {'form': form})

## 3. Forms (web/forms.py)
"""
Forms handle user input validation and processing.
"""

from django import forms
from .models import Comment

class CommentForm(forms.ModelForm):
    """Form for submitting comments."""
    class Meta:
        model = Comment
        fields = ['name', 'email', 'body']

## 4. URLs (config/urls.py)
"""
URL routing configuration for the project.
"""

from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from web.views import (
    PostListView,
    PostDetailView,
    PostCreateView,
    PostUpdateView,
    PostDeleteView,
    add_comment
)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', PostListView.as_view(), name='post_list'),
    path('post/<int:year>/<int:month>/<int:day>/<slug:slug>/',
         PostDetailView.as_view(), name='post_detail'),
    path('post/new/', PostCreateView.as_view(), name='post_create'),
    path('post/<int:year>/<int:month>/<int:day>/<slug:slug>/edit/',
         PostUpdateView.as_view(), name='post_update'),
    path('post/<int:year>/<int:month>/<int:day>/<slug:slug>/delete/',
         PostDeleteView.as_view(), name='post_delete'),
    path('post/<int:year>/<int:month>/<int:day>/<slug:slug>/comment/',
         add_comment, name='add_comment'),
    path('auth/', include('authentication.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

## 5. Authentication (authentication/urls.py)
"""
Authentication URLs and views.
"""

from django.urls import path
from .views import UserLoginView, UserLogoutView, UserRegisterView

urlpatterns = [
    path('login/', UserLoginView.as_view(), name='login'),
    path('logout/', UserLogoutView.as_view(), name='logout'),
    path('register/', UserRegisterView.as_view(), name='register'),
]

## 6. Authentication Views (authentication/views.py)
"""
Authentication views for user registration, login, and logout.
"""

from django.contrib.auth.views import LoginView, LogoutView
from django.views.generic.edit import CreateView
from django.urls import reverse_lazy
from django.contrib.auth.forms import UserCreationForm

class UserLoginView(LoginView):
    """View for user login."""
    template_name = 'authentication/login.html'
    redirect_authenticated_user = True

class UserLogoutView(LogoutView):
    """View for user logout."""
    template_name = 'authentication/logout.html'

class UserRegisterView(CreateView):
    """View for user registration."""
    form_class = UserCreationForm
    template_name = 'authentication/register.html'
    success_url = reverse_lazy('post_list')

## 7. Settings (config/settings.py)
"""
Django project settings.
"""

import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

SECRET_KEY = 'django-insecure-your-secret-key-here'

DEBUG = True

ALLOWED_HOSTS = []

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'web.apps.WebConfig',
    'authentication.apps.AuthenticationConfig',
    'database.apps.DatabaseConfig',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'config.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [os.path.join(BASE_DIR, 'templates')],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'config.wsgi.application'

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': os.path.join(BASE_DIR, 'db.sqlite3'),
    }
}

AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]

LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'UTC'
USE_I18N = True
USE_L10N = True
USE_TZ = True

STATIC_URL = '/static/'
STATICFILES_DIRS = [os.path.join(BASE_DIR, 'static')]
STATIC_ROOT = os.path.join(BASE_DIR, 'staticfiles')

MEDIA_URL = '/media/'
MEDIA_ROOT = os.path.join(BASE_DIR, 'media')

LOGIN_URL = 'login'
LOGIN_REDIRECT_URL = 'post_list'
LOGOUT_REDIRECT_URL = 'post_list'

## 8. Testing (testing/test_models.py)
"""
Unit tests for models and views.
"""

from django.test import TestCase
from django.contrib.auth.models import User
from web.models import Post, Category, Comment

class ModelTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )
        self.category = Category.objects.create(
            name='Test Category',
            slug='test-category'
        )
        self.post = Post.objects.create(
            title='Test Post',
            slug='test-post',
            author=self.user,
            content='Test content',
            status='published'
        )
        self.post.categories.add(self.category)
        self.comment = Comment.objects.create(
            post=self.post,
            name='Test Commenter',
            email='test@example.com',
            body='Test comment'
        )

    def test_category_creation(self):
        self.assertEqual(self.category.name, 'Test Category')
        self.assertEqual(str(self.category), 'Test Category')

    def test_post_creation(self):
        self.assertEqual(self.post.title, 'Test Post')
        self.assertEqual(str(self.post), 'Test Post')
        self.assertEqual(self.post.author.username, 'testuser')
        self.assertEqual(self.post.categories.count(), 1)

    def test_comment_creation(self):
        self.assertEqual(self.comment.name, 'Test Commenter')
        self.assertEqual(str(self.comment), 'Comment by Test Commenter on Test Post')
        self.assertTrue(self.comment.active)

class ViewTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )
        self.client.login(username='testuser', password='testpass123')

    def test_post_list_view(self):
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Test Post')

    def test_post_detail_view(self):
        response = self.client.get('/post/2023/1/1/test-post/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Test content')

## 9. Application Configuration (web/apps.py)
"""
Web application configuration.
"""

from django.apps import AppConfig

class WebConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'web'

## 10. Authentication Application Configuration (authentication/apps.py)
"""
Authentication application configuration.
"""

from django.apps import AppConfig

class AuthenticationConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'authentication'

## 11. Database Application Configuration (database/apps.py)
"""
Database application configuration.
"""

from django.apps import AppConfig

class DatabaseConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'database'