import subprocess
import tempfile
import os
import sys

from config.settings import Settings
from core.logger import log_error


def run_in_sandbox(code: str) -> dict:
    """
    PURPOSE:
    - Safely execute Python code in isolated temp environment
    - Prevent crashes / infinite loops
    - Return structured result

    OUTPUT:
    {
        "ok": True/False,
        "output": "...",
        "error": "..."
    }
    """

    temp_path = None

    if not code or not code.strip():
        return {
            "ok": False,
            "output": "",
            "error": "Empty code"
        }

    try:
        with tempfile.NamedTemporaryFile(
            delete=False,
            suffix=".py",
            mode="w",
            encoding="utf-8"
        ) as f:
            f.write(code)
            f.flush()  # ✅ ensure write
            temp_path = f.name

        result = subprocess.run(
            [sys.executable, temp_path],
            capture_output=True,
            text=True,
            timeout=Settings.TEST_TIMEOUT
        )

        # ✅ safe slicing BEFORE strip
        stdout = (result.stdout or "")[:2000].strip()
        stderr = (result.stderr or "")[:2000].strip()

        if result.returncode == 0:
            return {
                "ok": True,
                "output": stdout,
                "error": ""
            }

        error_output = stderr or stdout or "Execution failed"

        return {
            "ok": False,
            "output": "",
            "error": error_output[:500]
        }

    except subprocess.TimeoutExpired:
        return {
            "ok": False,
            "output": "",
            "error": "Execution timeout (possible infinite loop)"
        }

    except Exception as e:
        log_error(f"[SANDBOX] Execution failed: {e}")
        return {
            "ok": False,
            "output": "",
            "error": str(e)[:500]
        }

    finally:
        try:
            if temp_path and os.path.exists(temp_path):
                os.remove(temp_path)
        except Exception:
            pass