from django.http import JsonResponse


# Create your views here.
def user_face(request):
    return JsonResponse({"message": "User endpoint working"})