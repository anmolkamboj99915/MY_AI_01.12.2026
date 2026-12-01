from core.functions.logging.logger import log_info, log_error


class TaskPlanner:
    """
    Stage-6 Task Planner

    Purpose:
    - Convert goals → executable tasks

    Task = smallest unit executable by ExecutionLoop

    Ensures:
    - Valid structure
    - Compatible with CodeGenerator
    """

    def __init__(self):
        pass

    # ---------------------------
    # SAFETY HELPERS
    # ---------------------------

    def _safe_dict(self, data):
        return data if isinstance(data, dict) else {}

    def _safe_list(self, data):
        if isinstance(data, (list, tuple, set)):
            return list(data)
        return []

    def _safe_str(self, value):
        try:
            return str(value or "").strip()
        except Exception:
            return ""

    # ---------------------------
    # MAIN ENTRY
    # ---------------------------

    def plan(self, goal):
        """
        Input: goal dict
        Output: list of tasks
        """

        try:
            goal = self._safe_dict(goal)

            goal_type = self._safe_str(goal.get("type"))
            project = self._safe_dict(goal.get("project"))

            if not goal_type or not project:
                return []

            if goal_type == "generate_missing_files":
                return self._plan_missing_files(goal)

            if goal_type == "improve_structure":
                return self._plan_structure_improvement(goal)

            if goal_type == "expand_features":
                return self._plan_feature_expansion(goal)

            if goal_type == "refactor_project":
                return self._plan_refactor(goal)

            log_info(f"[TASK_PLANNER] Unknown goal type → {goal_type}")
            return []

        except Exception as e:
            log_error(f"[TASK_PLANNER] Planning failed → {e}")
            return []

    # ---------------------------
    # PLAN TYPES
    # ---------------------------

    def _plan_missing_files(self, goal):
        tasks = []

        project = self._safe_dict(goal.get("project"))
        files = self._safe_list(goal.get("files"))

        for f in files:
            file_path = self._safe_str(f)

            if not file_path:
                continue

            tasks.append({
                "type": "generate_file",
                "file_path": file_path,
                "project": project,
                "priority": "high",
                "context": {
                    "reason": "missing_file"
                }
            })

        return tasks

    def _plan_structure_improvement(self, goal):
        project = self._safe_dict(goal.get("project"))

        return [
            {
                "type": "generate_file",
                "file_path": "main.py",
                "project": project,
                "priority": "high",
                "context": {
                    "reason": "structure_improvement"
                }
            },
            {
                "type": "generate_file",
                "file_path": "config.py",
                "project": project,
                "priority": "medium",
                "context": {
                    "reason": "structure_improvement"
                }
            }
        ]

    def _plan_feature_expansion(self, goal):
        tasks = []

        project = self._safe_dict(goal.get("project"))
        features = self._safe_list(goal.get("features"))

        feature_file_map = {
            "add_validation": "validators.py",
            "add_validation_layer": "validators.py",
            "add_caching": "cache.py",
            "add_token_refresh": "auth_refresh.py",
            "add_testing": "tests/test_main.py",
            "add_config": "config.py"
        }

        for f in features:
            key = self._safe_str(f)

            file_path = feature_file_map.get(key)

            if not file_path:
                continue

            tasks.append({
                "type": "generate_file",
                "file_path": file_path,
                "project": project,
                "priority": "medium",
                "context": {
                    "reason": f
                }
            })

        return tasks

    def _plan_refactor(self, goal):
        project = self._safe_dict(goal.get("project"))

        return [
            {
                "type": "refactor_project",
                "project": project,
                "priority": "low",
                "context": {
                    "reason": "refactor_needed"
                }
            }
        ]

    # ---------------------------
    # DEBUG
    # ---------------------------

    def validate_task(self, task):
        """
        Ensures task integrity
        """
        try:
            if not isinstance(task, dict):
                return False

            if not task.get("type"):
                return False

            if task.get("type") == "generate_file" and not task.get("file_path"):
                return False

            if not isinstance(task.get("project"), dict):
                return False

            return True

        except Exception:
            return False