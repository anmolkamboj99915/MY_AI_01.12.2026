from core.functions.logging.logger import log_error


class PlanningEngine:
    """
    Stage 24: Planning Engine
    """

    def build_plan(self, tasks):
        try:
            if not isinstance(tasks, list):
                return []

            tasks = self._normalize(tasks)
            tasks = self._assign_priority(tasks)

            tasks = sorted(
                tasks,
                key=lambda t: t.get("priority", 1),
                reverse=True
            )

            return tasks

        except Exception as e:
            log_error(f"[STAGE24] Planning failed → {e}")
            return tasks if isinstance(tasks, list) else []

    def _normalize(self, tasks):
        normalized = []

        for t in tasks:
            if not isinstance(t, dict):
                continue

            t_copy = dict(t)  # ✅ FIX: avoid mutation

            t_copy.setdefault("type", "file_task")
            t_copy.setdefault("priority", 1)
            t_copy.setdefault("file", None)

            normalized.append(t_copy)

        return normalized

    def _assign_priority(self, tasks):
        updated = []

        for t in tasks:
            try:
                t = dict(t)  # ✅ FIX: avoid mutation
                task_type = t.get("type")

                base = self._safe_priority(t.get("priority"), 1)

                if task_type == "syntax_task":
                    t["priority"] = max(base, 5)

                elif task_type == "semantic_task":
                    t["priority"] = max(base, 4)

                elif task_type == "runtime_task":
                    t["priority"] = max(base, 3)

                elif task_type == "test_task":
                    t["priority"] = max(base, 2)

                elif task_type == "dependency_task":
                    t["priority"] = max(base, 4)

                else:
                    t["priority"] = max(base, 1)

                updated.append(t)

            except Exception:
                continue

        return updated

    def _safe_priority(self, value, default=1):
        try:
            v = int(value)
            return v if v >= 0 else default
        except Exception:
            return default