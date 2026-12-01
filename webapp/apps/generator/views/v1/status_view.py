from django.http import JsonResponse
from core.functions.logging.logger import logger
from core.main_course.job_manager import JobManager
import uuid

from .utils import method_not_allowed


def job_status(request, job_id):
    """Return the current state of a generation job."""

    request_id = str(uuid.uuid4())

    if request.method != "GET":
        return method_not_allowed(request_id)

    # ---------------- JOB ID VALIDATION ----------------
    if not job_id:
        return JsonResponse({
            "status": "error",
            "request_id": request_id,
            "message": "job_id is required"
        }, status=400)

    try:
        job = JobManager.get_job(job_id, request_id=request_id)

        if not job:
            return JsonResponse({
                "status": "error",
                "request_id": request_id,
                "message": "Job not found"
            }, status=404)

        return JsonResponse({
            "status": "success",
            "request_id": request_id,
            "job": job
        })

    except Exception as e:
        logger.exception(
            f"Job status failed → {e}",
            extra={"request_id": request_id}
        )

        return JsonResponse({
            "status": "error",
            "request_id": request_id,
            "message": str(e)
        }, status=500)
