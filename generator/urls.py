from django.urls import path
from .views import generate, job_status

urlpatterns = [
    path("generate/", generate, name="generate"),
    path("status/<str:job_id>/", job_status, name="job_status"),
]