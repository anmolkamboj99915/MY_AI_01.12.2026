from core.logger import log_error
from collections import OrderedDict


class ProjectMemory:
    """
    PURPOSE:
    - Store project-wide intelligence
    - Track issues, fixes, and dependencies per file
    - Enable cross-file reasoning

    STRUCTURE:
    {
        "file_path": {
            "issues": [...],
            "last_code_hash": "...",
            "dependencies": {...}
        }
    }

    GUARANTEE:
    - Never raises exception
    - Always returns safe data
    """

    def __init__(self, max_files: int = 500):
        self.data = OrderedDict()
        self.max_files = max_files

    # -----------------------------------
    # SAVE FILE STATE
    # -----------------------------------
    def save(self, file_path: str, issues=None, dependencies=None, code_hash=None):
        if not file_path:
            return

        try:
            if file_path in self.data:
                # move to end (most recent)
                existing = self.data.pop(file_path)
                self.data[file_path] = existing
            else:
                self.data[file_path] = {}

            if issues is not None:
                self.data[file_path]["issues"] = issues

            if dependencies is not None:
                self.data[file_path]["dependencies"] = dependencies

            if code_hash is not None:
                self.data[file_path]["last_code_hash"] = code_hash

            # prevent uncontrolled growth
            if len(self.data) > self.max_files:
                self.data.popitem(last=False)  # remove oldest

        except Exception as e:
            log_error(f"[PROJECT_MEMORY] Save failed: {e}")

    # -----------------------------------
    # GET FILE DATA
    # -----------------------------------
    def get(self, file_path: str) -> dict:
        try:
            if file_path in self.data:
                value = self.data.pop(file_path)
                self.data[file_path] = value  # move to end (recent)
                return value
            return {}
        except Exception:
            return {}

    # -----------------------------------
    # GET ISSUES
    # -----------------------------------
    def get_issues(self, file_path: str) -> list:
        try:
            return self.data.get(file_path, {}).get("issues", [])
        except Exception:
            return []

    # -----------------------------------
    # GET DEPENDENCIES
    # -----------------------------------
    def get_dependencies(self, file_path: str) -> dict:
        try:
            return self.data.get(file_path, {}).get("dependencies", {})
        except Exception:
            return {}

    # -----------------------------------
    # CHECK IF FILE CHANGED
    # -----------------------------------
    def is_changed(self, file_path: str, new_hash: str) -> bool:
        try:
            old_hash = self.data.get(file_path, {}).get("last_code_hash")
            return old_hash != new_hash
        except Exception:
            return True

    # -----------------------------------
    # CLEAR MEMORY
    # -----------------------------------
    def clear(self):
        try:
            self.data.clear()
        except Exception as e:
            log_error(f"[PROJECT_MEMORY] Clear failed: {e}")