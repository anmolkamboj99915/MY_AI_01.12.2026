from core.functions.logging.logger import log_error


class ExecutionGraph:
    """
    Stage 24: Execution Graph
    """

    def __init__(self):
        self.nodes = []
        self.dependencies = {}
        self.completed = set()

    def build(self, tasks):
        self.nodes = []
        self.dependencies = {}
        self.completed = set()

        try:
            if not isinstance(tasks, list):
                return []

            for i, task in enumerate(tasks):
                task_id = self._task_id(task, i)

                self.nodes.append({
                    "id": task_id,
                    "task": task
                })

                # ✅ FIXED: pass index
                self.dependencies[task_id] = self._infer_dependencies(task, tasks, i)

            return self.nodes

        except Exception as e:
            log_error(f"[STAGE24] Graph build failed → {e}")
            return []

    def get_ready_tasks(self):
        ready = []

        try:
            for node in self.nodes:
                tid = node["id"]

                if tid in self.completed:
                    continue

                deps = self.dependencies.get(tid, set())

                if all(d in self.completed for d in deps):
                    ready.append(node)

            return ready

        except Exception:
            return []

    def mark_done(self, task_id):
        try:
            self.completed.add(task_id)
        except Exception:
            pass

    def is_complete(self):
        return len(self.completed) == len(self.nodes)

    def _task_id(self, task, index):
        try:
            file = task.get("file", "unknown")
            return f"{file}:{index}"
        except Exception:
            return str(index)

    def _infer_dependencies(self, task, all_tasks, current_index):
        deps = set()

        try:
            file = task.get("file")

            for i, t in enumerate(all_tasks):
                # ✅ FIX 1: avoid self-dependency
                if i == current_index:
                    continue

                # ✅ FIX 2: avoid circular dependency
                if t.get("file") == file and i < current_index:
                    deps.add(self._task_id(t, i))

        except Exception:
            pass

        return deps