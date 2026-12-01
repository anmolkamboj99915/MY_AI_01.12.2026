bash
#!/bin/bash

# Fallback Project Setup Script
# Sets up a Django blog website with models, views, authentication, and testing

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Project directory
PROJECT_DIR="fallback_project"
VENV_DIR="venv"

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}Python3 is not installed. Please install Python3 and try again.${NC}"
    exit 1
fi

# Check if pip is installed
if ! command -v pip3 &> /dev/null; then
    echo -e "${RED}pip3 is not installed. Please install pip3 and try again.${NC}"
    exit 1
fi

# Create project directory if it doesn't exist
if [ ! -d "$PROJECT_DIR" ]; then
    echo -e "${YELLOW}Creating project directory: $PROJECT_DIR${NC}"
    mkdir -p "$PROJECT_DIR"
fi

cd "$PROJECT_DIR"

# Create virtual environment
if [ ! -d "$VENV_DIR" ]; then
    echo -e "${YELLOW}Creating virtual environment...${NC}"
    python3 -m venv "$VENV_DIR"
fi

# Activate virtual environment
source "$VENV_DIR/bin/activate"

# Upgrade pip
pip install --upgrade pip

# Install Django
echo -e "${YELLOW}Installing Django...${NC}"
pip install django

# Create Django project
if [ ! -d "config" ]; then
    echo -e "${YELLOW}Creating Django project: config${NC}"
    django-admin startproject config .
fi

# Create apps directory
if [ ! -d "apps" ]; then
    mkdir -p apps
fi

# Create blog app
if [ ! -d "apps/blog" ]; then
    echo -e "${YELLOW}Creating blog app...${NC}"
    python manage.py startapp blog apps/blog
fi

# Configure settings.py
SETTINGS_FILE="config/settings.py"

if [ -f "$SETTINGS_FILE" ]; then
    echo -e "${YELLOW}Configuring Django settings...${NC}"

    # Backup original settings
    cp "$SETTINGS_FILE" "${SETTINGS_FILE}.bak"

    # Update INSTALLED_APPS
    sed -i '/^INSTALLED_APPS = \[/,/^\]/ {
        /^]/i\    '"'blog'," apps/blog
    }' "$SETTINGS_FILE"

    # Update DATABASES
    sed -i '/^DATABASES = {/,/^}/c\DATABASES = {\n    '"'default': {\n        '"'ENGINE': '"'django.db.backends.sqlite3'"',\n        '"'NAME': BASE_DIR / '"'db.sqlite3'"',\n    }\n}"' "$SETTINGS_FILE"

    # Add static and media settings
    if ! grep -q "STATIC_URL" "$SETTINGS_FILE"; then
        cat << 'EOF' >> "$SETTINGS_FILE"

# Static files (CSS, JavaScript, Images)
STATIC_URL = 'static/'
STATICFILES_DIRS = [BASE_DIR / 'static']

# Media files
MEDIA_URL = 'media/'
MEDIA_ROOT = BASE_DIR / 'media'
EOF
    fi

    # Add authentication settings
    if ! grep -q "LOGIN_URL" "$SETTINGS_FILE"; then
        cat << 'EOF' >> "$SETTINGS_FILE"

# Authentication
LOGIN_URL = 'login'
LOGIN_REDIRECT_URL = 'blog:post_list'
LOGOUT_REDIRECT_URL = 'blog:post_list'
EOF
    fi
fi

# Create static and media directories
mkdir -p static media

# Create blog models
BLOG_MODELS_FILE="apps/blog/models.py"

cat > "$BLOG_MODELS_FILE" << 'EOF'
from django.db import models
from django.contrib.auth.models import User
from django.urls import reverse
from django.utils import timezone

class Category(models.Model):
    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)

    class Meta:
        verbose_name_plural = "Categories"

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse('blog:category_detail', kwargs={'slug': self.slug})

class Post(models.Model):
    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('published', 'Published'),
    ]

    title = models.CharField(max_length=200)
    slug = models.SlugField(unique_for_date='publish_date')
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='blog_posts')
    content = models.TextField()
    publish_date = models.DateTimeField(default=timezone.now)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='draft')
    categories = models.ManyToManyField(Category, related_name='posts')

    class Meta:
        ordering = ['-publish_date']

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse('blog:post_detail', kwargs={
            'year': self.publish_date.year,
            'month': self.publish_date.month,
            'day': self.publish_date.day,
            'slug': self.slug
        })

class Comment(models.Model):
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='comments')
    author = models.ForeignKey(User, on_delete=models.CASCADE)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    active = models.BooleanField(default=True)

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return f'Comment by {self.author.username} on {self.post.title}'
EOF

# Create blog views
BLOG_VIEWS_FILE="apps/blog/views.py"

cat > "$BLOG_VIEWS_FILE" << 'EOF'
from django.shortcuts import render, get_object_or_404, redirect
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.auth.decorators import login_required
from django.urls import reverse_lazy
from django.utils import timezone
from .models import Post, Comment, Category
from .forms import CommentForm

class PostListView(ListView):
    model = Post
    template_name = 'blog/post_list.html'
    context_object_name = 'posts'
    paginate_by = 5

    def get_queryset(self):
        return Post.objects.filter(status='published', publish_date__lte=timezone.now())

class PostDetailView(DetailView):
    model = Post
    template_name = 'blog/post_detail.html'
    context_object_name = 'post'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['comment_form'] = CommentForm()
        context['comments'] = self.object.comments.filter(active=True)
        return context

class PostCreateView(LoginRequiredMixin, CreateView):
    model = Post
    fields = ['title', 'content', 'categories']
    template_name = 'blog/post_form.html'

    def form_valid(self, form):
        form.instance.author = self.request.user
        return super().form_valid(form)

class PostUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = Post
    fields = ['title', 'content', 'categories']
    template_name = 'blog/post_form.html'

    def form_valid(self, form):
        form.instance.author = self.request.user
        return super().form_valid(form)

    def test_func(self):
        post = self.get_object()
        return self.request.user == post.author

class PostDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    model = Post
    template_name = 'blog/post_confirm_delete.html'
    success_url = reverse_lazy('blog:post_list')

    def test_func(self):
        post = self.get_object()
        return self.request.user == post.author

@login_required
def add_comment(request, year, month, day, slug):
    post = get_object_or_404(Post, slug=slug, publish_date__year=year,
                            publish_date__month=month, publish_date__day=day)
    if request.method == 'POST':
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.post = post
            comment.author = request.user
            comment.save()
            return redirect('blog:post_detail', year=year, month=month, day=day, slug=slug)
    return redirect('blog:post_detail', year=year, month=month, day=day, slug=slug)

class CategoryDetailView(ListView):
    model = Post
    template_name = 'blog/category_detail.html'
    context_object_name = 'posts'
    paginate_by = 5

    def get_queryset(self):
        self.category = get_object_or_404(Category, slug=self.kwargs['slug'])
        return Post.objects.filter(categories=self.category, status='published', publish_date__lte=timezone.now())

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['category'] = self.category
        return context
EOF

# Create blog forms
BLOG_FORMS_FILE="apps/blog/forms.py"

cat > "$BLOG_FORMS_FILE" << 'EOF'
from django import forms
from .models import Comment

class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ['content']
EOF

# Create blog URLs
BLOG_URLS_FILE="apps/blog/urls.py"

cat > "$BLOG_URLS_FILE" << 'EOF'
from django.urls import path
from . import views

app_name = 'blog'

urlpatterns = [
    path('', views.PostListView.as_view(), name='post_list'),
    path('<int:year>/<int:month>/<int:day>/<slug:slug>/', views.PostDetailView.as_view(), name='post_detail'),
    path('create/', views.PostCreateView.as_view(), name='post_create'),
    path('<int:year>/<int:month>/<int:day>/<slug:slug>/update/', views.PostUpdateView.as_view(), name='post_update'),
    path('<int:year>/<int:month>/<int:day>/<slug:slug>/delete/', views.PostDeleteView.as_view(), name='post_delete'),
    path('<int:year>/<int:month>/<int:day>/<slug:slug>/comment/', views.add_comment, name='add_comment'),
    path('category/<slug:slug>/', views.CategoryDetailView.as_view(), name='category_detail'),
]
EOF

# Create project URLs
PROJECT_URLS_FILE="config/urls.py"

if [ -f "$PROJECT_URLS_FILE" ]; then
    echo -e "${YELLOW}Configuring project URLs...${NC}"

    # Backup original URLs
    cp "$PROJECT_URLS_FILE" "${PROJECT_URLS_FILE}.bak"

    # Update import and urlpatterns
    sed -i '/^from django.contrib/c\from django.contrib import admin\nfrom django.urls import path, include\nfrom django.conf import settings\nfrom django.conf.urls.static import static' "$PROJECT_URLS_FILE"

    sed -i '/^urlpatterns = \[/,/^\]/ {
        /^]/i\    path('"'"'admin/'"'", admin.site.urls),\n    path('"'"'blog/'"'", include('"'"'blog.urls'"'"', namespace='"'"'blog'"'"')),\n    path('"'"'accounts/'"'", include('"'"'django.contrib.auth.urls'"'"')),'
    }' "$PROJECT_URLS_FILE"

    # Add static and media URLs
    if ! grep -q "static(" "$PROJECT_URLS_FILE"; then
        cat << 'EOF' >> "$PROJECT_URLS_FILE"

if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
EOF
    fi
fi

# Create templates directory
mkdir -p templates/blog

# Create base template
BASE_TEMPLATE_FILE="templates/blog/base.html"

cat > "$BASE_TEMPLATE_FILE" << 'EOF'
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{% block title %}Fallback Blog{% endblock %}</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
    <style>
        .post-header { margin-bottom: 20px; }
        .post-meta { color: #666; font-size: 0.9em; }
        .comment { margin-left: 20px; border-left: 1px solid #ddd; padding-left: 15px; }
    </style>
</head>
<body>
    <nav class="navbar navbar-expand-lg navbar-dark bg-dark">
        <div class="container">
            <a class="navbar-brand" href="{% url 'blog:post_list' %}">Fallback Blog</a>
            <div class="navbar-nav">
                {% if user.is_authenticated %}
                    <span class="navbar-text me-3">Hello, {{ user.username }}</span>
                    <a class="nav-link" href="{% url 'blog:post_create' %}">New Post</a>
                    <a class="nav-link" href="{% url 'logout' %}">Logout</a>
                {% else %}
                    <a class="nav-link" href="{% url 'login' %}">Login</a>
                    <a class="nav-link" href="{% url 'signup' %}">Sign Up</a>
                {% endif %}
            </div>
        </div>
    </nav>

    <div class="container mt-4">
        {% block content %}
        {% endblock %}
    </div>

    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js"></script>
</body>
</html>
EOF

# Create post list template
POST_LIST_TEMPLATE_FILE="templates/blog/post_list.html"

cat > "$POST_LIST_TEMPLATE_FILE" << 'EOF'
{% extends "blog/base.html" %}

{% block title %}Blog Posts{% endblock %}

{% block content %}
    <h1 class="mb-4">Blog Posts</h1>

    {% for post in posts %}
        <div class="card mb-4">
            <div class="card-body">
                <h2 class="card-title">
                    <a href="{{ post.get_absolute_url }}">{{ post.title }}</a>
                </h2>
                <div class="post-meta mb-2">
                    Published {{ post.publish_date|date:"F d, Y" }} by {{ post.author.username }}
                    {% if post.categories.all %}
                        in
                        {% for category in post.categories.all %}
                            <a href="{% url 'blog:category_detail' slug=category.slug %}">{{ category.name }}</a>{% if not forloop.last %}, {% endif %}
                        {% endfor %}
                    {% endif %}
                </div>
                <p class="card-text">{{ post.content|truncatewords:30 }}</p>
                <a href="{{ post.get_absolute_url }}" class="btn btn-primary">Read More</a>
            </div>
        </div>
    {% empty %}
        <p>No posts yet.</p>
    {% endfor %}

    {% include "pagination.html" %}
{% endblock %}
EOF

# Create post detail template
POST_DETAIL_TEMPLATE_FILE="templates/blog/post_detail.html"

cat > "$POST_DETAIL_TEMPLATE_FILE" << 'EOF'
{% extends "blog/base.html" %}

{% block title %}{{ post.title }}{% endblock %}

{% block content %}
    <article>
        <h1>{{ post.title }}</h1>
        <div class="post-meta mb-3">
            Published {{ post.publish_date|date:"F d, Y" }} by {{ post.author.username }}
            {% if post.categories.all %}
                in
                {% for category in post.categories.all %}
                    <a href="{% url 'blog:category_detail' slug=category.slug %}">{{ category.name }}</a>{% if not forloop.last %}, {% endif %}
                {% endfor %}
            {% endif %}
        </div>

        <div class="mb-4">
            {{ post.content|linebreaks }}
        </div>

        {% if user == post.author %}
            <div class="mb-4">
                <a href="{% url 'blog:post_update' post.publish_date.year post.publish_date.month post.publish_date.day post.slug %}" class="btn btn-warning">Edit</a>
                <a href="{% url 'blog:post_delete' post.publish_date.year post.publish_date.month post.publish_date.day post.slug %}" class="btn btn-danger">Delete</a>
            </div>
        {% endif %}
    </article>

    <section class="mt-5">
        <h3>Comments ({{ comments.count }})</h3>

        {% for comment in comments %}
            <div class="comment mb-3">
                <div class="d-flex justify-content-between">
                    <strong>{{ comment.author.username }}</strong>
                    <small class="text-muted">{{ comment.created_at|timesince }} ago</small>
                </div>
                <p>{{ comment.content }}</p>
            </div>
        {% empty %}
            <p>No comments yet.</p>
        {% endfor %}

        {% if user.is_authenticated %}
            <div class="mt-4">
                <h4>Add a comment</h4>
                <form method="post" action="{% url 'blog:add_comment' post.publish_date.year post.publish_date.month post.publish_date.day post.slug %}">
                    {% csrf_token %}
                    {{ comment_form.as_p }}
                    <button type="submit" class="btn btn-primary">Submit</button>
                </form>
            </div>
        {% else %}
            <p>Please <a href="{% url 'login' %}">login</a> to leave a comment.</p>
        {% endif %}
    </section>
{% endblock %}
EOF

# Create post form template
POST_FORM_TEMPLATE_FILE="templates/blog/post_form.html"

cat > "$POST_FORM_TEMPLATE_FILE" << 'EOF'
{% extends "blog/base.html" %}

{% block title %}{% if object %}Edit Post{% else %}Create Post{% endif %}{% endblock %}

{% block content %}
    <h1>{% if object %}Edit Post{% else %}Create Post{% endif %}</h1>

    <form method="post">
        {% csrf_token %}

        {{ form.as_p }}

        <button type="submit" class="btn btn-primary">Save</button>
        <a href="{% if object %}{{ object.get_absolute_url }}{% else %}{% url 'blog:post_list' %}{% endif %}" class="btn btn-secondary">Cancel</a>
    </form>
{% endblock %}
EOF

# Create post confirm delete template
POST_CONFIRM_DELETE_TEMPLATE_FILE="templates/blog/post_confirm_delete.html"

cat > "$POST_CONFIRM_DELETE_TEMPLATE_FILE" << 'EOF'
{% extends "blog/base.html" %}

{% block title %}Delete Post{% endblock %}

{% block content %}
    <h1>Delete Post</h1>

    <p>Are you sure you want to delete "{{ object.title }}"?</p>

    <form method="post">
        {% csrf_token %}
        <button type="submit" class="btn btn-danger">Confirm Delete</button>
        <a href="{{ object.get_absolute_url }}" class="btn btn-secondary">Cancel</a>
    </form>
{% endblock %}
EOF

# Create category detail template
CATEGORY_DETAIL_TEMPLATE_FILE="templates/blog/category_detail.html"

cat > "$CATEGORY_DETAIL_TEMPLATE_FILE" << 'EOF'
{% extends "blog/base.html" %}

{% block title %}Posts in {{ category.name }}{% endblock %}

{% block content %}
    <h1>Posts in {{ category.name }}</h1>

    {% for post in posts %}
        <div class="card mb-4">
            <div class="card-body">
                <h2 class="card-title">
                    <a href="{{ post.get_absolute_url }}">{{ post.title }}</a>
                </h2>
                <div class="post-meta mb-2">
                    Published {{ post.publish_date|date:"F d, Y" }} by {{ post.author.username }}
                </div>
                <p class="card-text">{{ post.content|truncatewords:30 }}</p>
                <a href="{{ post.get_absolute_url }}" class="btn btn-primary">Read More</a>
            </div>
        </div>
    {% empty %}
        <p>No posts in this category yet.</p>
    {% endfor %}

    {% include "pagination.html" %}
{% endblock %}
EOF

# Create pagination template
PAGINATION_TEMPLATE_FILE="templates/pagination.html"

cat > "$PAGINATION_TEMPLATE_FILE" << 'EOF'
{% if is_paginated %}
    <nav aria-label="Page navigation">
        <ul class="pagination justify-content-center">
            {% if page_obj.has_previous %}
                <li class="page-item">
                    <a class="page-link" href="?page={{ page_obj.previous_page_number }}">Previous</a>
                </li>
            {% endif %}

            {% for num in page_obj.paginator.page_range %}
                {% if page_obj.number == num %}
                    <li class="page-item active"><a class="page-link" href="#">{{ num }}</a></li>
                {% elif num > page_obj.number|add:'-3' and num < page_obj.number|add:'3' %}
                    <li class="page-item"><a class="page-link" href="?page={{ num }}">{{ num }}</a></li>
                {% endif %}
            {% endfor %}

            {% if page_obj.has_next %}
                <li class="page-item">
                    <a class="page-link" href="?page={{ page_obj.next_page_number }}">Next</a>
                </li>
            {% endif %}
        </ul>
    </nav>
{% endif %}
EOF

# Create authentication views and templates
AUTH_VIEWS_FILE="apps/authentication/views.py"

mkdir -p apps/authentication/templates/authentication

cat > "$AUTH_VIEWS_FILE" << 'EOF'
from django.shortcuts import render, redirect
from django.contrib.auth import login, logout
from django.contrib.auth.forms import UserCreationForm
from django.views.generic import CreateView
from django.urls import reverse_lazy

class SignUpView(CreateView):
    form_class = UserCreationForm
    template_name = 'authentication/signup.html'
    success_url = reverse_lazy('blog:post_list')

    def form_valid(self, form):
        response = super().form_valid(form)
        login(self.request, self.object)
        return response
EOF

# Create authentication URLs
AUTH_URLS_FILE="apps/authentication/urls.py"

cat > "$AUTH_URLS_FILE" << 'EOF'
from django.urls import path
from . import views

app_name = 'authentication'

urlpatterns = [
    path('signup/', views.SignUpView.as_view(), name='signup'),
]
EOF

# Update project URLs for authentication
if grep -q "path('accounts/'" "config/urls.py"; then
    sed -i '/path.*accounts/a\    path('"'"'signup/'"'", include('"'"'authentication.urls'"'"', namespace='"'"'authentication'"'"')),' "config/urls.py"
fi

# Create signup template
SIGNUP_TEMPLATE_FILE="apps/authentication/templates/authentication/signup.html"

cat > "$SIGNUP_TEMPLATE_FILE" << 'EOF'
{% extends "blog/base.html" %}

{% block title %}Sign Up{% endblock %}

{% block content %}
    <div class="row justify-content-center">
        <div class="col-md-6">
            <h2 class="mb-4">Sign Up</h2>

            <form method="post">
                {% csrf_token %}

                {{ form.as_p }}

                <button type="submit" class="btn btn-primary">Sign Up</button>
            </form>

            <p class="mt-3">Already have an account? <a href="{% url 'login' %}">Log In</a></p>
        </div>
    </div>
{% endblock %}
EOF

# Create authentication templates extending base
AUTH_BASE_TEMPLATE_FILE="apps/authentication/templates/authentication/base.html"

cat > "$AUTH_BASE_TEMPLATE_FILE" << 'EOF'
{% extends "blog/base.html" %}

{% block content %}
    <div class="row justify-content-center">
        <div class="col-md-6">
            {% block auth_content %}
            {% endblock %}
        </div>
    </div>
{% endblock %}
EOF

# Update signup template to extend auth base
sed -i 's/{% extends "blog\/base.html" %}/{% extends "authentication/base.html" %}/' "$SIGNUP_TEMPLATE_FILE"

# Create tests
TESTS_DIR="apps/blog/tests"

mkdir -p "$TESTS_DIR"

# Create blog tests
BLOG_TESTS_FILE="$TESTS_DIR/test_models.py"

cat > "$BLOG_TESTS_FILE" << 'EOF'
from django.test import TestCase
from django.contrib.auth.models import User
from ..models import Post, Comment, Category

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

    def test_category_creation(self):
        self.assertEqual(self.category.name, 'Test Category')
        self.assertEqual(self.category.slug, 'test-category')
        self.assertEqual(str(self.category), 'Test Category')

    def test_post_creation(self):
        self.assertEqual(self.post.title, 'Test Post')
        self.assertEqual(self.post.slug, 'test-post')
        self.assertEqual(self.post.author.username, 'testuser')
        self.assertEqual(self.post.status, 'published')
        self.assertEqual(str(self.post), 'Test Post')
        self.assertTrue(self.post.categories.filter(name='Test Category').exists())

    def test_post_get_absolute_url(self):
        url = self.post.get_absolute_url()
        self.assertIn(str(self.post.publish_date.year), url)
        self.assertIn(str(self.post.publish_date.month), url)
        self.assertIn(str(self.post.publish_date.day), url)
        self.assertIn(self.post.slug, url)

    def test_comment_creation(self):
        comment = Comment.objects.create(
            post=self.post,
            author=self.user,
            content='Test comment'
        )
        self.assertEqual(comment.post, self.post)
        self.assertEqual(comment.author, self.user)
        self.assertEqual(comment.content, 'Test comment')
        self.assertTrue(comment.active)
        self.assertEqual(str(comment), f'Comment by {self.user.username} on {self.post.title}')
EOF

# Create views tests
VIEWS_TESTS_FILE="$TESTS_DIR/test_views.py"

cat > "$VIEWS_TESTS_FILE" << 'EOF'
from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from ..models import Post, Comment, Category

class ViewTests(TestCase):
    def setUp(self):
        self.client = Client()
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
            status='published',
            publish_date='2023-01-01 12:00:00'
        )
        self.post.categories.add(self.category)

    def test_post_list_view(self):
        response = self.client.get(reverse('blog:post_list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Test Post')
        self.assertTemplateUsed(response, 'blog/post_list.html')

    def test_post_detail_view(self):
        response = self.client.get(self.post.get_absolute_url())
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Test Post')
        self.assertContains(response, 'Test content')
        self.assertTemplateUsed(response, 'blog/post_detail.html')

    def test_post_create_view_authenticated(self):
        self.client.login(username='testuser', password='testpass123')
        response = self.client.get(reverse('blog:post_create'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'blog/post_form.html')

        response = self.client.post(reverse('blog:post_create'), {
            'title': 'New Post',
            'content': 'New content',
            'categories': [self.category.id]
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Post.objects.filter(title='New Post').exists())

    def test_post_create_view_unauthenticated(self):
        response = self.client.get(reverse('blog:post_create'))
        self.assertEqual(response.status_code, 302)
        self.assertIn('/accounts/login/', response.url)

    def test_post_update_view_authenticated_owner(self):
        self.client.login(username='testuser', password='testpass123')
        response = self.client.get(self.post.get_update_url())
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'blog/post_form.html')

        response = self.client.post(self.post.get_update_url(), {
            'title': 'Updated Post',
            'content': 'Updated content',
            'categories': [self.category.id]
        })
        self.assertEqual(response.status_code, 302)
        self.post.refresh_from_db()
        self.assertEqual(self.post.title, 'Updated Post')

    def test_post_update_view_authenticated_not_owner(self):
        other_user = User.objects.create_user(
            username='otheruser',
            password='testpass123'
        )
        self.client.login(username='otheruser', password='testpass123')
        response = self.client.get(self.post.get_update_url())
        self.assertEqual(response.status_code, 403)

    def test_post_delete_view_authenticated_owner(self):
        self.client.login(username='testuser', password='testpass123')
        response = self.client.get(self.post.get_delete_url())
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'blog/post_confirm_delete.html')

        response = self.client.post(self.post.get_delete_url())
        self.assertEqual(response.status_code, 302)
        self.assertFalse(Post.objects.filter(title='Test Post').exists())

    def test_post_delete_view_authenticated_not_owner(self):
        other_user = User.objects.create_user(
            username='otheruser',
            password='testpass123'
        )
        self.client.login(username='otheruser', password='testpass123')
        response = self.client.get(self.post.get_delete_url())
        self.assertEqual(response.status_code, 403)

    def test_add_comment_view(self):
        self.client.login(username='testuser', password='testpass123')
        response = self.client.post(
            reverse('blog:add_comment', args=[
                self.post.publish_date.year,
                self.post.publish_date.month,
                self.post.publish_date.day,
                self.post.slug
            ]),
            {'content': 'Test comment'}
        )
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Comment.objects.filter(content='Test comment').exists())

    def test_category_detail_view(self):
        response = self.client.get(
            reverse('blog:category_detail', args=[self.category.slug])
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Test Post')
        self.assertTemplateUsed(response, 'blog/category_detail.html')

    def test_signup_view(self):
        response = self.client.get(reverse('authentication:signup'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'authentication/signup.html')

        response = self.client.post(reverse('authentication:signup'), {
            'username': 'newuser',
            'password1': 'newpass123',
            'password2': 'newpass123'
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue(User.objects.filter(username='newuser').exists())
        self.assertIn('_auth_user_id', self.client.session)

# Helper methods for Post model
def get_update_url(self):
    return reverse('blog:post_update', args=[
        self.publish_date.year,
        self.publish_date.month,
        self.publish_date.day,
        self.slug
    ])

def get_delete_url(self):
    return reverse('blog:post_delete', args=[
        self.publish_date.year,
        self.publish_date.month,
        self.publish_date.day,
        self.slug
    ])

Post.get_update_url = get_update_url
Post.get_delete_url = get_delete_url
EOF

# Create forms tests
FORMS_TESTS_FILE="$TESTS_DIR/test_forms.py"

cat > "$FORMS_TESTS_FILE" << 'EOF'
from django.test import TestCase
from ..forms import CommentForm

class FormTests(TestCase):
    def test_comment_form_valid(self):
        form = CommentForm(data={'content': 'Test comment'})
        self.assertTrue(form.is_valid())

    def test_comment_form_invalid(self):
        form = CommentForm(data={'content': ''})
        self.assertFalse(form.is_valid())
        self.assertIn('content', form.errors)
EOF

# Update settings.py to include test apps
if [ -f "$SETTINGS_FILE" ]; then
    echo -e "${YELLOW}Configuring test settings...${NC}"

    # Add test apps to INSTALLED_APPS
    sed -i '/^INSTALLED_APPS = \[/,/^\]/ {
        /^]/i\    '"'blog.tests'," apps/blog/tests
    }' "$SETTINGS_FILE"

    # Add test database settings
    if ! grep -q "TEST" "$SETTINGS_FILE"; then
        cat << 'EOF' >> "$SETTINGS_FILE"

# Test settings
TEST_RUNNER = 'django.test.runner.DiscoverRunner'
EOF
    fi
fi

# Create requirements.txt
echo -e "${YELLOW}Creating requirements.txt...${NC}"
pip freeze > requirements.txt

# Run migrations
echo -e "${YELLOW}Running migrations...${NC}"
python manage.py makemigrations
python manage.py migrate

# Create superuser (non-interactive)
echo -e "${YELLOW}Creating superuser...${NC}"
echo "from django.contrib.auth import get_user_model; User = get_user_model(); User.objects.create_superuser('admin', 'admin@example.com', 'adminpass123')" | python manage.py shell

# Collect static files
echo -e "${YELLOW}Collecting static files...${NC}"
python manage.py collectstatic --noinput

echo -e "${GREEN}Setup complete!${NC}"
echo -e "${YELLOW}To run the project:${NC}"
echo -e "  cd $PROJECT_DIR"
echo -e "  source $VENV_DIR/bin/activate"
echo -e "  python manage.py runserver"