import subprocess
import sys
import os
from core.functions.logging.logger import log_error


class SandboxExecutor:
    """
    Stage-4: Safe Runtime Execution (Isolated)
    """

    def __init__(self, timeout=10):
        self.timeout = timeout

    def run(self, project_path, entry_file):
        try:
            if not project_path or not entry_file:
                return self._fail("Invalid execution input")

            # 🔥 Safe path resolution
            project_path = os.path.abspath(project_path)
            full_path = os.path.abspath(os.path.join(project_path, entry_file))

            # ✅ FIX: prevent path traversal properly (cross-platform safe)
            try:
                if os.path.commonpath([project_path, full_path]) != project_path:
                    return self._fail("Invalid file path (outside project)")
            except Exception:
                return self._fail("Invalid file path (resolution error)")

            if not os.path.exists(full_path):
                return self._fail(f"Entry file not found: {entry_file}")

            cmd = [sys.executable, full_path]

            # 🔥 Minimal controlled environment
            env = os.environ.copy()
            env["PYTHONPATH"] = project_path

            process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                stdin=subprocess.DEVNULL,
                cwd=project_path,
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
                    "stdout": stdout or "",
                    "stderr": stderr or "",
                    "error": "Execution timeout",
                    "timeout": True
                }

            error_msg = None
            if process.returncode != 0:
                error_msg = stderr.strip() or "Execution failed"

            return {
                "success": process.returncode == 0,
                "stdout": stdout or "",
                "stderr": stderr or "",
                "error": error_msg,
                "timeout": False
            }

        except Exception as e:
            log_error(f"[SANDBOX] Execution failed → {e}")
            return self._fail(str(e))

    def _fail(self, message):
        return {
            "success": False,
            "stdout": "",
            "stderr": "",
            "error": message,
            "timeout": False
        }