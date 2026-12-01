from django.http import JsonResponse


def health_check(request):
    """Return the service's basic health status."""
    return JsonResponse({"status": "ok"})