import time
from core.functions.logging.logger import logger
from .store import JOBS, JOBS_LOCK


def update_job_data(job_id, status=None, progress=None, result=None, error=None, request_id=None):

    if not job_id or not isinstance(job_id, str):
        logger.error(f"Invalid job_id → {job_id}")
        return

    with JOBS_LOCK:
        job = JOBS.get(job_id)

        if not job:
            logger.error(f"Job not found → {job_id}")
            return

        if status:
            job["status"] = status

        if progress:
            job["progress"] = progress

        if result is not None:
            job["result"] = result if isinstance(result, (dict, list, str, int, float, bool, type(None))) else str(result)

        if error:
            job["error"] = str(error)

        current_time = time.time()
        job["updated_at"] = current_time

        # capture values safely inside lock
        status_val = job.get("status")
        progress_val = job.get("progress")

    logger.info(f"Job updated → {job_id} | status={status_val} | progress={progress_val}")


def fail_job_data(job_id, error_message, request_id=None):

    if not job_id or not isinstance(job_id, str):
        logger.error(f"Invalid job_id → {job_id}")
        return

    with JOBS_LOCK:
        job = JOBS.get(job_id)
        if not job:
            logger.error(f"Job not found → {job_id}")
            return

        job["status"] = "failed"
        job["error"] = str(error_message)

        current_time = time.time()
        job["updated_at"] = current_time

    logger.error(f"Job failed → {job_id} → {error_message}")


def complete_job_data(job_id, result, request_id=None):

    if not job_id or not isinstance(job_id, str):
        logger.error(f"Invalid job_id → {job_id}")
        return

    with JOBS_LOCK:
        job = JOBS.get(job_id)
        if not job:
            logger.error(f"Job not found → {job_id}")
            return

        job["status"] = "completed"
        job["result"] = result if isinstance(result, (dict, list, str, int, float, bool, type(None))) else str(result)

        current_time = time.time()
        job["updated_at"] = current_time

    logger.info(f"Job completed → {job_id}")