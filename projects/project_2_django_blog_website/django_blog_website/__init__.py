# django_blog_website/__init__.py
from django.core.signals import request_started
from django.dispatch import receiver

@receiver(request_started)
def on_request_started(sender, **kwargs):
    pass