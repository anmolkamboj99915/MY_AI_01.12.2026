from core.functions.logging.logger import log_error


class MultiAgentCoordinator:
    """
    Stage 24: Multi-Agent Coordinator
    """

    def __init__(self, coordination_memory=None):
        self.agents = {}
        self.memory = coordination_memory

    def register(self, name, handler):
        if callable(handler):
            self.agents[name] = handler

    def run(self, context):
        results = {}
        used_agents = []

        try:
            agent_names = context.get("agents", [])

            if not agent_names:
                return {"errors": [], "fixes": []}

            for name in agent_names:
                agent = self.agents.get(name)

                if not agent:
                    continue

                try:
                    output = agent(context)

                    if isinstance(output, dict):
                        results[name] = output
                        used_agents.append(name)

                except Exception as e:
                    log_error(f"[STAGE24][{name}] failed → {e}")

            merged = self._merge(results)

            self._learn(used_agents, merged, context=context)

            return merged

        except Exception as e:
            log_error(f"[STAGE24] Coordinator failed → {e}")
            return {"errors": [], "fixes": []}

    def _merge(self, results):
        merged = {
            "errors": [],
            "fixes": []
        }

        try:
            for r in results.values():
                if not isinstance(r, dict):
                    continue

                errs = r.get("errors", [])
                fxs = r.get("fixes", [])

                if isinstance(errs, list):
                    merged["errors"].extend(errs)

                if isinstance(fxs, list):
                    merged["fixes"].extend(fxs)

            merged["errors"] = self._dedup(merged["errors"])
            merged["fixes"] = self._dedup(merged["fixes"])

        except Exception:
            pass

        return merged

    def _learn(self, agents, merged, context=None):
        if not self.memory:
            return

        try:
            errors = merged.get("errors", [])
            fixes = merged.get("fixes", [])

            # ✅ FIXED success logic
            success = (
                isinstance(errors, list) and len(errors) == 0
                and isinstance(fixes, list) and len(fixes) > 0
            )

            task_type = None
            if isinstance(context, dict):
                task_type = context.get("task", {}).get("type", "general")

            self.memory.store(agents, success, task_type=task_type)

        except Exception as e:
            log_error(f"[STAGE24] Memory update failed → {e}")

    def _dedup(self, items):
        seen = set()
        result = []

        for i in items:
            if not isinstance(i, dict):
                # ✅ FIXED: preserve non-dict items
                if i not in seen:
                    seen.add(i)
                    result.append(i)
                continue

            key = (
                i.get("type"),
                str(i.get("message") or i.get("fix")).strip(),
                i.get("file"),
                i.get("line")
            )

            if key not in seen:
                seen.add(key)
                result.append(i)

        return result