from core.functions.logging.logger import log_error

try:
    from .sub_agent_factory import SubAgentFactory
except Exception:
    SubAgentFactory = None


class SubAgentRouter:
    """
    Stage-16: Sub-Agent Router

    PURPOSE:
    - Decide which expert agent to use
    - Route tasks intelligently
    - Aggregate expert insights

    DESIGN:
    - Lightweight decision logic
    - Multi-agent collaboration support
    - Safe fallback
    """

    def __init__(self):
        try:
            self.factory = SubAgentFactory() if SubAgentFactory else None
        except Exception:
            self.factory = None

    # -----------------------------
    # MAIN ROUTER
    # -----------------------------

    def route(self, task, context=None):
        """
        Route task to appropriate sub-agents
        """
        try:
            if not isinstance(task, dict):
                return []

            agent_types = self._decide_agents(task, context)

            results = []

            for atype in agent_types:
                if self.factory and hasattr(self.factory, "create"):
                    agent = self.factory.create(atype)
                else:
                    agent = None

                if not agent:
                    continue

                try:
                    output = agent.process(task)
                    if output:
                        results.append(output)
                except Exception as e:
                    log_error(f"[ROUTER] Agent failed → {atype} → {e}")

            return results

        except Exception as e:
            log_error(f"[ROUTER] Routing failed → {e}")
            return []

    # -----------------------------
    # DECISION LOGIC
    # -----------------------------

    def _decide_agents(self, task, context):
        """
        Determine which agents should handle the task
        """
        try:
            task_type = str(task.get("type") or "").lower()
            description = str(task.get("description") or "").lower()

            selected = set()

            # -----------------------------
            # TYPE-BASED RULES
            # -----------------------------

            if "bug" in task_type or "error" in task_type:
                selected.add("debug")

            if "feature" in task_type:
                selected.add("code")
                selected.add("architecture")

            if "optimize" in task_type or "performance" in task_type:
                selected.add("optimization")

            # -----------------------------
            # DESCRIPTION-BASED RULES
            # -----------------------------

            if "refactor" in description or "structure" in description:
                selected.add("architecture")

            if "improve" in description:
                selected.add("code")

            if "learn" in description or "pattern" in description:
                selected.add("learning")

            # -----------------------------
            # DEFAULT FALLBACK
            # -----------------------------

            if not selected:
                selected.add("code")

            return list(selected)

        except Exception as e:
            log_error(f"[ROUTER] Decision failed → {e}")
            return ["code"]

    # -----------------------------
    # MULTI-AGENT MERGE
    # -----------------------------

    def merge_outputs(self, outputs):
        """
        Combine multiple agent outputs into final guidance
        """
        try:
            if not isinstance(outputs, list):
                return {}

            actions = []
            hints = []

            for o in outputs:
                if not isinstance(o, dict):
                    continue

                action = o.get("action")
                hint = o.get("hint")

                if action:
                    actions.append(action)

                if hint:
                    hints.append(hint)

            return {
                "actions": actions,
                "hints": hints
            }

        except Exception as e:
            log_error(f"[ROUTER] Merge failed → {e}")
            return {}