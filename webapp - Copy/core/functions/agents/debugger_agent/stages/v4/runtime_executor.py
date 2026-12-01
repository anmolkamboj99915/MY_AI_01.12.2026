import re
from core.functions.logging.logger import log_info, log_error
from .sandbox import SandboxExecutor


class RuntimeExecutor:
    """
    Stage-4: Runtime Error Extractor
    """

    def __init__(self):
        self.sandbox = SandboxExecutor()

    def execute(self, project_path, entry_file, request_id=None):
        try:
            log_info("[RUNTIME] Executing project", request_id=request_id)

            result = self.sandbox.run(project_path, entry_file)

            if not isinstance(result, dict):
                return {"type": "runtime_error", "message": "Invalid runtime result"}

            if result.get("success"):
                return None

            error_output = result.get("stderr") or result.get("error") or ""

            parsed = self._parse_traceback(error_output)

            if parsed:
                log_info("[RUNTIME] Error detected", request_id=request_id)
                return parsed

            return {
                "type": "runtime_error",
                "file": None,
                "line": None,
                "message": error_output.strip()[:500]
            }

        except Exception as e:
            log_error(f"[RUNTIME] Execution failed → {e}", request_id=request_id)
            return {
                "type": "runtime_error",
                "file": None,
                "line": None,
                "message": str(e)
            }

    def _parse_traceback(self, text):
        """
        Extract deepest error location from traceback
        """
        try:
            if not text or not isinstance(text, str):
                return None

            # ✅ FIX 1: support both quote styles
            matches = re.findall(r'File ["\'](.+?)["\'], line (\d+)', text)

            file_path = None
            line_no = None

            if matches:
                # take LAST match (actual error location)
                file_path, line_no = matches[-1]
                line_no = int(line_no)

                # ✅ FIX 2: preserve relative path (DO NOT trim to filename)
                file_path = file_path.replace("\\", "/")

            # extract final error message
            lines = [l.strip() for l in text.splitlines() if l.strip()]
            error_line = lines[-1] if lines else "Runtime error"

            return {
                "type": "runtime_error",
                "file": file_path,
                "line": line_no,
                "message": error_line
            }

        except Exception:
            return None