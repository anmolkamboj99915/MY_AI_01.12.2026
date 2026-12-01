from core.main_course.job_manager.job_manager import JobManager
from core.functions.logging.logger import logger


def handle_success(job_id, project_path, request_id=None):

    # ---------------- VALIDATION ----------------
    if not job_id or not isinstance(job_id, str):
        raise ValueError("Invalid job_id")

    if not project_path or not isinstance(project_path, str):
        raise ValueError("Invalid project_path")

    logger.info(f"Job success → {job_id}", extra={"request_id": request_id})

    JobManager.complete_job(
        job_id,
        result={
            "project_path": project_path
        },
        request_id=request_id
    )


def handle_failure(job_id, error, request_id=None):

    # ---------------- VALIDATION ----------------
    if not job_id or not isinstance(job_id, str):
        raise ValueError("Invalid job_id")

    logger.error(f"Job failed → {job_id} → {error}", extra={"request_id": request_id})

    JobManager.fail_job(
        job_id,
        error_message=str(error),
        request_id=request_id
    )