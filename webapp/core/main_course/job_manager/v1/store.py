import time
from threading import Lock

# ---------------- IN-MEMORY JOB STORE ----------------
JOBS = {}
JOBS_LOCK = Lock()


def create_base_job(job_id):
    # Validate job_id
    if not job_id or not isinstance(job_id, str):
        raise ValueError("Invalid job_id")

    current_time = time.time()

    job = {
        "job_id": job_id,
        "status": "pending",
        "progress": "initialized",
        "result": None,
        "error": None,
        "created_at": current_time,
        "updated_at": current_time
    }

    return job