from core.functions.logging.logger import log_error


class AgentSelector:
    """
    Stage 24: Intelligent Agent Selector

    Responsibilities:
    - Generate candidate agents
    - Use AdaptiveRouter for final selection
    - Stay safe (never return empty)
    """

    def __init__(self, router=None):
        self.router = router

    # ---------------------------------------------------
    # MAIN SELECTOR
    # ---------------------------------------------------
    def select(self, task, context=None):
        try:
            candidates = self._get_candidates(task, context)

            # apply adaptive routing if available
            if self.router:
                selected = self.router.route(candidates, context=context)
            else:
                selected = candidates

            # SAFETY: never return empty
            return selected if selected else candidates

        except Exception as e:
            log_error(f"[STAGE24] Agent selection failed → {e}")
            return ["syntax"]  # safe fallback

    # ---------------------------------------------------
    # CANDIDATE GENERATION
    # ---------------------------------------------------
    def _get_candidates(self, task, context):
        agents = []

        if not isinstance(task, dict):
            return ["syntax"]

        file_name = task.get("file", "") or ""
        task_type = task.get("type", "")

        try:
            # ---------------- FILE TYPE ----------------
            if file_name.endswith(".py"):
                agents.extend(["syntax", "semantic", "runtime"])

            elif file_name.endswith(".js"):
                agents.extend(["syntax", "semantic"])

            elif file_name.endswith(".json"):
                agents.append("syntax")

            # ---------------- TASK TYPE ----------------
            if task_type == "test_task":
                agents.append("test")

            if task_type == "dependency_task":
                agents.append("dependency")

            # ---------------- CONTEXT SIGNALS ----------------
            if isinstance(context, dict):
                error_type = context.get("error_type", "")

                if "import" in error_type:
                    agents.append("dependency")

                if "test" in error_type:
                    agents.append("test")

                if "runtime" in error_type:
                    agents.append("runtime")

            # ---------------- DEFAULT SAFETY ----------------
            if not agents:
                agents = ["syntax"]

            # remove duplicates
            seen = set()
            ordered = []

            for a in agents:
                if a not in seen:
                    seen.add(a)
                    ordered.append(a)

            agents = ordered

            return agents

        except Exception:
            return ["syntax"]