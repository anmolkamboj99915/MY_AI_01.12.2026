from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt
from django.core.exceptions import ValidationError
import json

@csrf_exempt
@require_http_methods(["GET"])
def health_check(request):
    """
    Health check endpoint to verify the service is running.
    """
    return JsonResponse({"status": "healthy"}, status=200)

@csrf_exempt
@require_http_methods(["GET"])
def version_info(request):
    """
    Returns version information about the backend service.
    """
    return JsonResponse({
        "service": "fallback_project_backend",
        "version": "1.0.0",
        "environment": "development"
    }, status=200)

@csrf_exempt
@require_http_methods(["POST"])
def echo(request):
    """
    Echo endpoint that returns the received JSON payload.
    Useful for testing request handling and validation.
    """
    try:
        payload = json.loads(request.body)
        return JsonResponse({"received": payload}, status=200)
    except json.JSONDecodeError:
        return JsonResponse({"error": "Invalid JSON payload"}, status=400)
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)

@csrf_exempt
@require_http_methods(["GET"])
def not_found(request):
    """
    Fallback endpoint for undefined routes.
    """
    return JsonResponse({"error": "Endpoint not found"}, status=404)

def get_core_views():
    """
    Returns a dictionary of all core view functions.
    Useful for dynamic URL routing configuration.
    """
    return {
        'health_check': health_check,
        'version_info': version_info,
        'echo': echo,
        'not_found': not_found,
    }