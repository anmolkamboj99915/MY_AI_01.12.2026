import json
from django.http import JsonResponse


def validate_post_request(request, request_id):
    if request.method != "POST":
        return JsonResponse({
            "status": "error",
            "request_id": request_id,
            "message": "Only POST allowed"
        }, status=405)
    return None


def validate_json_request(request, request_id):
    content_type = request.content_type or request.META.get("CONTENT_TYPE", "")
    if "application/json" not in content_type:
        return JsonResponse({
            "status": "error",
            "request_id": request_id,
            "message": "Content-Type must be application/json"
        }, status=400)
    return None


def parse_json_body(request, request_id):
    try:
        if not request.body:
            raise ValueError("Empty body")
        return json.loads(request.body.decode("utf-8")), None
    except Exception:
        return None, JsonResponse({
            "status": "error",
            "request_id": request_id,
            "message": "Invalid JSON body"
        }, status=400)


def validate_prompt(body, request_id):
    prompt = body.get("prompt")
    if not prompt:
        return None, JsonResponse({
            "status": "error",
            "request_id": request_id,
            "message": "Prompt is required"
        }, status=400)
    return prompt, None


def method_not_allowed(request_id):
    return JsonResponse({
        "status": "error",
        "request_id": request_id,
        "message": "Only GET allowed"
    }, status=405)