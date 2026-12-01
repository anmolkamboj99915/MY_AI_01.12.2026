from django.http import JsonResponse


# Create your views here.
def user_face(request):
    """Return a simple response confirming that the users endpoint is available."""
    return JsonResponse({"message": "User endpoint working"})