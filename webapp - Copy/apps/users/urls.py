from django.urls import path
from .views import user_face
urlpatterns = [
    path('', user_face)
]
