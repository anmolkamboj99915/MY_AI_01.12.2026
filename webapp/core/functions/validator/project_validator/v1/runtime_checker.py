import os
import subprocess
import sys

from core.functions.logging.logger.logger import log_info, log_error


def run_django_check(project_path):

    errors = []

    if not project_path or not isinstance(project_path, str) or not os.path.exists(project_path):
        log_error("Invalid project_path", exc=None)
        return ["Invalid project path"]

    manage_py = os.path.join(project_path, "manage.py")

    if not os.path.exists(manage_py):
        log_info("manage.py not found → skipping Django runtime check")
        return errors

    try:
        result = subprocess.run(
            [sys.executable, "manage.py", "check"],
            cwd=project_path,
            capture_output=True,
            text=True,
            timeout=20
        )

        stderr = (result.stderr or "").strip()
        stdout = (result.stdout or "").strip()

        if result.returncode != 0:
            output = (stderr or stdout or "Unknown Django error")[:1000]

            error_msg = f"Runtime error in manage.py → {output}"

            log_error(error_msg, exc=None)
            errors.append(error_msg)

        else:
            log_info("Django check passed")

    except subprocess.TimeoutExpired:
        error_msg = "Runtime error in manage.py → Django check timed out"

        log_error(error_msg, exc=None)
        errors.append(error_msg)

    except Exception as e:
        error_msg = f"Runtime error in manage.py → {str(e)}"

        log_error(error_msg, exc=e)
        errors.append(error_msg)

    return errors