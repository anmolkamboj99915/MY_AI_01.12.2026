# simple_blog/__init__.py
from django.core.signals import request_finished
from django.dispatch import receiver

@receiver(request_finished)
def log_request_finished(sender, **kwargs):
    pass