from core.functions.logging.logger import log_error


class SelfPlanner:
    """
    Stage 24: Self Planner
    """

    def __init__(
        self,
        decomposer,
        planner,
        selector,
        coordinator,
        execution_graph
    ):
        self.decomposer = decomposer
        self.planner = planner
        self.selector = selector
        self.coordinator = coordinator
        self.graph = execution_graph

    def execute(self, project_files, context_builder=None):
        try:
            tasks = self.decomposer.decompose(project_files)

            if not tasks:
                return {"errors": [], "fixes": []}

            plan = self.planner.build_plan(tasks)

            self.graph.build(plan)

            final = {
                "errors": [],
                "fixes": []
            }

            while not self.graph.is_complete():

                ready_nodes = self.graph.get_ready_tasks()

                # ✅ FIX 1: detect stall
                if not ready_nodes:
                    log_error("[STAGE24] Execution stalled → unresolved dependencies")
                    break

                for node in ready_nodes:
                    task = node.get("task")
                    task_id = node.get("id")

                    context = {
                        "task": task
                    }

                    if callable(context_builder):
                        try:
                            extra = context_builder(task)
                            if isinstance(extra, dict):
                                context.update(extra)
                        except Exception:
                            pass

                    agents = self.selector.select(task, context=context)
                    context["agents"] = agents

                    result = self.coordinator.run(context)

                    # ✅ FIX 2: safe result handling
                    if not isinstance(result, dict):
                        result = {"errors": [], "fixes": []}

                    final["errors"].extend(result.get("errors", []))
                    final["fixes"].extend(result.get("fixes", []))

                    self.graph.mark_done(task_id)

            # ✅ FIX 3: deduplicate
            final["errors"] = self._dedup(final["errors"])
            final["fixes"] = self._dedup(final["fixes"])

            return final

        except Exception as e:
            log_error(f"[STAGE24] SelfPlanner failed → {e}")
            return {"errors": [], "fixes": []}

    def _dedup(self, items):
        seen = set()
        result = []

        for i in items:
            key = str(i)

            if key not in seen:
                seen.add(key)
                result.append(i)

        return result