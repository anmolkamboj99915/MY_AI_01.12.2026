"""
WSGI config for django_blog_website project.

It exposes the WSGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/4.2/howto/deployment/wsgi/
"""

import os
from django.core.wsgi import get_wsgi_application

# Set the default Django settings module for the 'django_blog_website' project.
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'django_blog_website.config.settings')

application = get_wsgi_application()