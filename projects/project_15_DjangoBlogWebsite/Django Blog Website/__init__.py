# Django Blog Website/__init__.py
from django.core.wsgi import get_wsgi_application
from django.conf import settings
import os

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Django Blog Website.config.settings')

application = get_wsgi_application()

def setup():
    from django.core.management import execute_from_command_line
    execute_from_command_line(['manage.py', 'migrate'])
    execute_from_command_line(['manage.py', 'collectstatic', '--noinput'])

if __name__ == '__main__':
    setup()