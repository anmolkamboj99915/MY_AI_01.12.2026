"""
WSGI config for Django Blog Website project.

It exposes the WSGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/4.2/howto/deployment/wsgi/
"""

import os
from django.core.wsgi import get_wsgi_application

# Set the default Django settings module for the 'fallback_project' project.
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Django Blog Website.settings')

application = get_wsgi_application()