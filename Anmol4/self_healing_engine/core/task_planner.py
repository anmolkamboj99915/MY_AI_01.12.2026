from core.logger import log_error


class TaskPlanner:
    """
    PURPOSE:
    - Convert issues → actionable tasks
    - Guide fixing strategy
    - Enable intelligent execution ordering

    OUTPUT:
    [
        {
            "task": "fix_syntax",
            "issue": {...}
        }
    ]

    GUARANTEE:
    - Deterministic output
    - Never raises exception
    """

    TASK_MAP = {
        "syntax": "fix_syntax",
        "runtime": "fix_runtime",
        "type": "fix_type",
        "security": "fix_security",
        "lint": "fix_lint",
        "logic_check": "fix_logic"
    }

    PRIORITY = {
        "fix_syntax": 1,
        "fix_runtime": 2,
        "fix_type": 3,
        "fix_security": 4,
        "fix_logic": 5,
        "fix_lint": 6
    }

    def plan(self, issues: list) -> list:
        if not issues or not isinstance(issues, list):
            return []

        try:
            tasks = []

            for issue in issues:
                if not isinstance(issue, dict):
                    continue

                issue_type_raw = str(issue.get("type", "")).lower()

                # ✅ normalize common patterns
                if "syntax" in issue_type_raw or "indent" in issue_type_raw:
                    task_type = "fix_syntax"
                elif "runtime" in issue_type_raw or "nameerror" in issue_type_raw:
                    task_type = "fix_runtime"
                elif "type" in issue_type_raw:
                    task_type = "fix_type"
                elif "security" in issue_type_raw:
                    task_type = "fix_security"
                elif "lint" in issue_type_raw:
                    task_type = "fix_lint"
                else:
                    task_type = "fix_logic"

                tasks.append({
                    "task": task_type,
                    "issue": issue
                })

            # sort by priority
            tasks = sorted(
                tasks,
                key=lambda x: self._priority(x.get("task"))
            )

            return tasks

        except Exception as e:
            log_error(f"[TASK_PLANNER] Failed: {e}")
            return []

    # -----------------------------------
    # INTERNAL PRIORITY SAFE GETTER
    # -----------------------------------
    def _priority(self, task: str) -> int:
        try:
            return self.PRIORITY.get(task, 999)
        except Exception:
            return 999