import os
import sys
import django
from django.core.wsgi import get_wsgi_application
from django.urls import path
from django.http import HttpResponse
from django.shortcuts import render

# Set up Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'django_blog_website.config.settings')
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Initialize Django
django.setup()

# Import models after Django setup
from django_blog_website.database.models import Post

def index(request):
    posts = Post.objects.all().order_by('-created_at')
    return render(request, 'frontend/index.html', {'posts': posts})

def post_detail(request, post_id):
    post = Post.objects.get(id=post_id)
    return render(request, 'frontend/post_detail.html', {'post': post})

# URL patterns
urlpatterns = [
    path('', index, name='index'),
    path('post/<int:post_id>/', post_detail, name='post_detail'),
]

# WSGI application
application = get_wsgi_application()

if __name__ == '__main__':
    from django.core.management import execute_from_command_line
    execute_from_command_line(sys.argv)