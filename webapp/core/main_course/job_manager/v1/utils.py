import time


# ---------------- COMMON HELPERS ----------------

def get_current_time():
    """
    Returns consistent timestamp.
    Centralized to avoid inconsistencies.
    """
    return time.time()


def validate_job_id(job_id):
    """
    Ensures job_id is valid.
    """
    if not job_id or not isinstance(job_id, str):
        raise ValueError("Invalid job_id")
    return job_id


def safe_str(value):
    """
    Ensures value is always string-safe.
    """
    if value is None:
        return ""
    return str(value)


def truncate_text(value, limit=10000):
    """
    Prevents oversized memory usage.
    """
    value = safe_str(value)
    return value[:limit]