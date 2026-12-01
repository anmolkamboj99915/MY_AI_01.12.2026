from core.main_course.job_manager.job_manager import JobManager
from core.functions.logging.logger import logger


def ensure_and_start_job(job_id, request_id=None):

    # ---------------- VALIDATION ----------------
    if not job_id or not isinstance(job_id, str):
        raise ValueError("Invalid job_id")

    logger.info(f"Initializing job → {job_id}", extra={"request_id": request_id})

    # ---------------- CREATE (SAFE) ----------------
    JobManager.create_job(job_id, request_id=request_id)

    # ---------------- START JOB ----------------
    JobManager.update_job(
        job_id,
        status="running",
        progress="starting",
        request_id=request_id
    )

    return JobManager.get_job(job_id, request_id=request_id)