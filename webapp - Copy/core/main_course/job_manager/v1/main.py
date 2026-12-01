from core.functions.logging.logger import logger
from .store import JOBS, JOBS_LOCK, create_base_job
from .operations import update_job_data, fail_job_data, complete_job_data


class JobManager:

    @staticmethod
    def create_job(job_id, request_id=None):

        if not job_id or not isinstance(job_id, str):
            logger.error(f"Invalid job_id → {job_id}", extra={"request_id": request_id})
            return None

        with JOBS_LOCK:
            if job_id in JOBS:
                logger.warning(f"Job already exists → {job_id}", extra={"request_id": request_id})
                return dict(JOBS[job_id])

            JOBS[job_id] = create_base_job(job_id)
            job_copy = dict(JOBS[job_id])

        logger.info(f"Job created → {job_id}", extra={"request_id": request_id})

        return job_copy

    # --------------------------------------------------

    @staticmethod
    def update_job(job_id, status=None, progress=None, result=None, error=None, request_id=None):
        update_job_data(job_id, status, progress, result, error, request_id)

    # --------------------------------------------------

    @staticmethod
    def get_job(job_id, request_id=None):

        if not job_id or not isinstance(job_id, str):
            logger.error(f"Invalid job_id → {job_id}", extra={"request_id": request_id})
            return None

        with JOBS_LOCK:
            job = JOBS.get(job_id)
            if job:
                job = dict(job)

        if not job:
            logger.warning(f"Job not found → {job_id}", extra={"request_id": request_id})
            return None

        return job

    # --------------------------------------------------

    @staticmethod
    def fail_job(job_id, error_message, request_id=None):
        fail_job_data(job_id, error_message, request_id)

    # --------------------------------------------------

    @staticmethod
    def complete_job(job_id, result, request_id=None):
        complete_job_data(job_id, result, request_id)