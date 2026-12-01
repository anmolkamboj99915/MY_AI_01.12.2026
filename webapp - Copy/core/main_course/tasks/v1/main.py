from core.functions.logging.logger import logger

from .job_initializer import ensure_and_start_job
from .job_executor import execute_generation


def run_generation_job(job_id, prompt, request_id=None):

    # ---------------- VALIDATION ----------------
    if not job_id or not isinstance(job_id, str):
        raise ValueError("Invalid job_id")

    if not prompt or not isinstance(prompt, str):
        raise ValueError("Invalid prompt")

    extra = {"request_id": request_id} if request_id else None

    # ---------------- INIT ----------------
    ensure_and_start_job(job_id, request_id)

    logger.info(
        f"Job execution started → {job_id}",
        extra=extra
    )

    try:

        # ---------------- EXECUTION ----------------
        project_path = execute_generation(job_id, prompt, request_id)

        logger.info(
            f"Job execution completed → {job_id}",
            extra=extra
        )

        return project_path

    except Exception as e:

        logger.error(
            f"Job execution failed → {job_id} → {e}",
            extra=extra
        )

        raise