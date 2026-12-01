import subprocess
import tempfile
import os
import sys

from core.logger import log_error


def run_tests(code: str) -> dict:
    """
    PURPOSE:
    - Execute test-style code safely
    - Future: integrate pytest / unit tests
    """

    temp_path = None

    if not code or not code.strip():
        return {
            "status": "failed",
            "output": "Empty test code"
        }

    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=".py", mode="w", encoding="utf-8") as f:
            f.write(code)
            f.flush()  # ✅ ensure file is written
            temp_path = f.name

        result = subprocess.run(
            [sys.executable, temp_path],
            capture_output=True,
            text=True,
            timeout=6
        )

        # ✅ safe slicing BEFORE strip
        stdout = (result.stdout or "")[:2000].strip()
        stderr = (result.stderr or "")[:2000].strip()

        if result.returncode == 0:
            return {
                "status": "passed",
                "output": stdout[:500]
            }

        error_output = stderr or stdout or "Test execution failed"

        return {
            "status": "failed",
            "output": error_output[:500]
        }

    except subprocess.TimeoutExpired:
        return {
            "status": "failed",
            "output": "Test execution timeout"
        }

    except Exception as e:
        log_error(f"[TEST_RUNNER] Failed: {e}")
        return {
            "status": "failed",
            "output": str(e)[:500]
        }

    finally:
        try:
            if temp_path and os.path.exists(temp_path):
                os.remove(temp_path)
        except Exception:
            pass