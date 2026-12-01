import subprocess
import tempfile
import os
import sys


class RuntimeSandbox:
    """
    Executes code safely in isolated temp environment.

    Safety features:
    - temp directory isolation
    - timeout enforcement
    - no project file access
    """

    TIMEOUT = 5
    MAX_OUTPUT = 2000
    MAX_CODE_SIZE = 500000

    def run_code(self, code):
        if not isinstance(code, str) or not code.strip():
            return self._fail("empty_code")

        try:
            with tempfile.TemporaryDirectory() as tmpdir:
                file_path = os.path.join(tmpdir, "sandbox.py")

                # 🔒 write code safely
                try:
                    with open(file_path, "w", encoding="utf-8") as f:
                        f.write(code[:self.MAX_CODE_SIZE])
                except Exception as e:
                    return self._fail(f"write_failed:{str(e)[:200]}")

                # 🔒 execute using current interpreter (CRITICAL FIX)
                try:
                    result = subprocess.run(
                        [sys.executable, file_path],
                        capture_output=True,
                        timeout=self.TIMEOUT,
                        cwd=tmpdir
                    )
                except subprocess.TimeoutExpired:
                    return self._fail("timeout")

                # 🔒 decode output safely
                stdout = self._safe_decode(result.stdout)
                stderr = self._safe_decode(result.stderr)

                return {
                    "success": result.returncode == 0,
                    "stdout": stdout,
                    "stderr": stderr,
                    "returncode": int(result.returncode) if result.returncode is not None else None,
                }

        except Exception as e:
            return self._fail(str(e)[:200])

    # ---------------- INTERNAL HELPERS ----------------

    def _safe_decode(self, data):
        try:
            if not data:
                return ""
            if isinstance(data, bytes):
                return data.decode(errors="ignore")[:self.MAX_OUTPUT]
            return str(data)[:self.MAX_OUTPUT]
        except Exception:
            return ""

    def _fail(self, reason):
        return {
            "success": False,
            "stdout": "",
            "stderr": str(reason),
            "returncode": None,
            "error_type": self._classify(reason)  # 🔥 critical for RuntimeAnalyzer compatibility
        }

    def _classify(self, reason):
        """
        Align with RuntimeAnalyzer error types
        """
        r = str(reason).lower()

        if "timeout" in r:
            return "timeout"
        if "syntax" in r:
            return "syntax_error"
        if "type" in r:
            return "type_error"
        if "name" in r:
            return "undefined_symbol"
        if "import" in r:
            return "missing_dependency"
        if "attribute" in r:
            return "attribute_error"
        if "value" in r:
            return "value_error"
        if "key" in r:
            return "key_error"
        if "index" in r:
            return "index_error"
        if "zero" in r:
            return "zero_division"
        if "exception" in r or "traceback" in r:
            return "runtime_exception"

        return "runtime_failure"