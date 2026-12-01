import subprocess
import sys
import os
from core.functions.logging.logger import log_info, log_error


class TestRunner:
    """
    Stage-8: Test Execution Engine

    Runs project tests safely (pytest/unittest fallback)
    """

    def __init__(self, timeout=20):
        self.timeout = timeout

    def run(self, project_path):
        try:
            if not project_path or not os.path.exists(project_path):
                return self._fail("Invalid project path")

            log_info("[TEST_RUNNER] Running tests")

            # ---- Try pytest first ----
            result = self._run_command(
                [sys.executable, "-m", "pytest", "-q"],
                project_path
            )

            # ✅ FIX: fallback only if pytest NOT executed (not when tests fail)
            if result.get("executed"):
                return result

            # ---- Fallback: unittest ----
            result = self._run_command(
                [sys.executable, "-m", "unittest", "discover"],
                project_path
            )

            return result

        except Exception as e:
            log_error(f"[TEST_RUNNER] Failed → {e}")
            return self._fail(str(e))

    def _run_command(self, cmd, cwd):
        try:
            env = os.environ.copy()
            env["PYTHONPATH"] = cwd  # ✅ FIX: ensure project imports work

            process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                cwd=cwd,
                text=True,
                env=env
            )

            try:
                stdout, stderr = process.communicate(timeout=self.timeout)
            except subprocess.TimeoutExpired:
                process.kill()
                stdout, stderr = process.communicate()

                return {
                    "success": False,
                    "output": stdout or "",
                    "error": stderr or "Test execution timeout",
                    "timeout": True,
                    "executed": True
                }

            return {
                "success": process.returncode == 0,
                "output": stdout or "",
                "error": stderr or "",
                "timeout": False,
                "executed": True
            }

        except FileNotFoundError:
            return {
                "success": False,
                "output": "",
                "error": "",
                "timeout": False,
                "executed": False
            }

        except Exception as e:
            log_error(f"[TEST_RUNNER] Command failed → {e}")
            return self._fail(str(e))

    def _fail(self, message):
        return {
            "success": False,
            "output": "",
            "error": message,
            "timeout": False,
            "executed": False
        }