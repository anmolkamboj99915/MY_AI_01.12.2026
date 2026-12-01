import os
import shutil
import time

from core.functions.logging.logger import log_info, log_error


class SelfModificationEngine:
    """
    Stage-11: Controlled Self Modification Engine

    PURPOSE:
    - Apply safe improvements to system
    - Modify only non-critical parts
    - Always validate before applying

    SAFETY:
    - No core system modification
    - Backup before change
    - Reject unsafe operations
    """

    def __init__(self, base_path=None):
        try:
            self.base_path = base_path or os.getcwd()
        except Exception:
            self.base_path = "."

        # 🔒 protected paths (never modify)
        self.protected_paths = [
            "runtime/queue_manager.py",
            "runtime/autonomous_loop.py",
            "runtime/task_executor.py",
        ]

    # -----------------------------
    # MAIN ENTRY
    # -----------------------------

    def apply_modification(self, task, context=None):
        """
        Entry point for modification execution
        """
        try:
            if not isinstance(task, dict):
                return False

            action = task.get("action")

            if action == "enhance_validation_rules":
                return self._safe_log("Validation rules improvement planned")

            if action == "improve_clustering_quality":
                return self._safe_log("Clustering refinement suggested")

            if action == "increase_pattern_coverage":
                return self._safe_log("Pattern coverage expansion suggested")

            if action == "refactor_non_critical":
                return self._refactor_non_critical(context)

            log_info(f"[SELF_MOD] Unsupported modification → {action}")
            return False

        except Exception as e:
            log_error(f"[SELF_MOD] Apply failed → {e}")
            return False

    # -----------------------------
    # SAFE OPERATIONS
    # -----------------------------

    def _safe_log(self, message):
        """
        Non-destructive improvement (placeholder execution)
        """
        log_info(f"[SELF_MOD] {message}")
        return True

    def _refactor_non_critical(self, context):
        """
        Controlled file-level refactor (safe scope)
        """
        try:
            file_path = None

            if isinstance(context, dict):
                file_path = context.get("file_path")

            if not file_path:
                return False

            if self._is_protected(file_path):
                log_info(f"[SELF_MOD] Skipped protected file → {file_path}")
                return False

            full_path = os.path.abspath(os.path.join(self.base_path, file_path))

            # 🔒 enforce inside base_path
            if not full_path.startswith(os.path.abspath(self.base_path)):
                log_error(f"[SELF_MOD] Unsafe path blocked → {file_path}")
                return False

            if not os.path.exists(full_path):
                return False

            # 🔒 BACKUP FIRST
            backup_path = f"{full_path}.bak_{int(time.time())}"
            shutil.copy(full_path, backup_path)

            # 🔧 SAFE MODIFICATION (example: whitespace cleanup)
            with open(full_path, "r", encoding="utf-8", errors="ignore") as f:
                content = f.read()

            cleaned = self._basic_cleanup(content)

            temp_path = f"{full_path}.tmp"

            with open(temp_path, "w", encoding="utf-8") as f:
                f.write(cleaned)

            os.replace(temp_path, full_path)  # atomic swap

            log_info(f"[SELF_MOD] Refactored safely → {file_path}")

            return True

        except Exception as e:
            log_error(f"[SELF_MOD] Refactor failed → {e}")
            return False

    # -----------------------------
    # VALIDATION
    # -----------------------------

    def _is_protected(self, file_path):
        try:
            normalized = file_path.replace("\\", "/").lower()

            for p in self.protected_paths:
                if p in normalized:
                    return True

            return False

        except Exception:
            return True

    def _basic_cleanup(self, content):
        """
        Very safe transformation only
        """
        try:
            lines = content.splitlines()
            cleaned = []

            for line in lines:
                cleaned.append(line.rstrip())

            return "\n".join(cleaned) + "\n"

        except Exception:
            return content