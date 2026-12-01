from core.functions.logging.logger import log_error


class TaskDecomposer:
    """
    Stage 24: Task Decomposer
    """

    def decompose(self, project_files):
        try:
            if not isinstance(project_files, list):
                return []

            tasks = []

            for idx, item in enumerate(project_files):
                if not isinstance(item, dict):
                    continue

                file_path = item.get("file")
                code = item.get("code")

                if not file_path or code is None:
                    continue

                task = {
                    # ✅ FIX 2: unique id
                    "id": f"{file_path}:{idx}",
                    "type": "file_task",
                    "file": file_path,
                    "code": code,
                    # ✅ FIX 1: aligned priority scale
                    "priority": self._infer_priority(file_path)
                }

                tasks.append(task)

            return tasks

        except Exception as e:
            log_error(f"[STAGE24] Task decomposition failed → {e}")
            return []

    def _infer_priority(self, file_path):
        """
        Higher number = higher priority (aligned with planner)
        """
        try:
            name = str(file_path).lower()

            if any(k in name for k in ["main.py", "app.py", "server.py"]):
                return 5

            if "config" in name or "settings" in name:
                return 4

            if "test" in name:
                return 2

            return 3

        except Exception:
            return 1