# Django Blog Website/__init__.py
from django.core.wsgi import get_wsgi_application
from django.conf import settings
import os

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Django Blog Website.config.settings')

application = get_wsgi_application()

def setup():
    """Initialize Django application with default settings."""
    if not settings.configured:
        settings.configure(
            DEBUG=True,
            SECRET_KEY='django-insecure-default-key-for-dev-only',
            INSTALLED_APPS=[
                'django.contrib.admin',
                'django.contrib.auth',
                'django.contrib.contenttypes',
                'django.contrib.sessions',
                'django.contrib.messages',
                'django.contrib.staticfiles',
                'ai_ml',
                'api',
                'authentication',
                'config',
                'database',
            ],
            MIDDLEWARE=[
                'django.middleware.security.SecurityMiddleware',
                'django.contrib.sessions.middleware.SessionMiddleware',
                'django.middleware.common.CommonMiddleware',
                'django.middleware.csrf.CsrfViewMiddleware',
                'django.contrib.auth.middleware.AuthenticationMiddleware',
                'django.contrib.messages.middleware.MessageMiddleware',
                'django.middleware.clickjacking.XFrameOptionsMiddleware',
            ],
            ROOT_URLCONF='Django Blog Website.config.urls',
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': os.path.join(os.path.dirname(__file__), 'db.sqlite3'),
                }
            },
            AUTH_PASSWORD_VALIDATORS=[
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
            ],
            LANGUAGE_CODE='en-us',
            TIME_ZONE='UTC',
            USE_I18N=True,
            USE_TZ=True,
            STATIC_URL='/static/',
            DEFAULT_AUTO_FIELD='django.db.models.BigAutoField',
        )

if __name__ == '__main__':
    setup()
    application = get_wsgi_application()