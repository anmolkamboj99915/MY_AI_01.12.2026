import subprocess
from core.logger import log_error
from tools.sandbox_runner import run_in_sandbox


class Tester:
    """
    PURPOSE:
    - Execute code safely
    - Detect runtime errors
    - Prevent infinite execution
    - Return structured result
    """

    def run(self, code: str) -> dict:
        # temp_path = None  # defensive (future-proof)

        if not code or not code.strip():
            return {
                "status": "error",
                "output": "Empty code"
            }

        try:
            result = run_in_sandbox(code)

            # ✅ validate result structure
            if not isinstance(result, dict):
                return {
                    "status": "error",
                    "output": "Invalid sandbox response"
                }

            ok = result.get("ok", False)

            if ok is True:
                return {
                    "status": "stable",
                    "output": ""
                }

            error_msg = result.get("error")

            if not error_msg:
                error_msg = result.get("output") or "Execution failed"
            if not error_msg:
                error_msg = "Execution failed"

            return {
                "status": "error",
                "output": str(error_msg)[:2000]  # ✅ limit output size
            }

        except subprocess.TimeoutExpired:
            return {
                "status": "error",
                "output": "Execution timeout (possible infinite loop)"
            }

        except Exception as e:
            log_error(f"[TESTER] Execution failed: {e}")
            return {
                "status": "error",
                "output": str(e)[:2000]
            }

        finally:
            # ✅ defensive cleanup (future-proof)
            # try:
            #     if temp_path and os.path.exists(temp_path):
            #         os.remove(temp_path)
            # except Exception:
                pass