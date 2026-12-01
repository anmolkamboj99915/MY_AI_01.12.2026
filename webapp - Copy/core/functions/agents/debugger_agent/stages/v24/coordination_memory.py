from core.functions.logging.logger import log_error


class CoordinationMemory:
    """
    Stage 24: Coordination Memory
    """

    def __init__(self):
        self.combo_memory = {}
        self.task_memory = {}

    def store(self, agents, success, task_type=None):
        try:
            if not agents:
                return

            key = tuple(sorted(list(agents)))  # ✅ normalized

            entry = self.combo_memory.setdefault(
                key,
                {"success": 0, "fail": 0}
            )

            if success:
                entry["success"] += 1
            else:
                entry["fail"] += 1

            if task_type:
                tmem = self.task_memory.setdefault(task_type, {})
                for agent in agents:
                    stats = tmem.setdefault(agent, {"success": 0, "fail": 0})
                    if success:
                        stats["success"] += 1
                    else:
                        stats["fail"] += 1

        except Exception as e:
            log_error(f"[STAGE24] Memory store failed → {e}")

    def score_combo(self, agents):
        try:
            key = tuple(sorted(list(agents)))  # ✅ FIXED

            data = self.combo_memory.get(key)

            if not data:
                return 0.5

            total = data["success"] + data["fail"]
            if total == 0:
                return 0.5

            return data["success"] / total

        except Exception:
            return 0.5

    def score_agent(self, agent):
        try:
            total_success = 0
            total = 0

            for combo, data in self.combo_memory.items():
                if agent in combo:
                    total_success += data["success"]
                    total += data["success"] + data["fail"]

            if total == 0:
                return 0.5

            return total_success / total

        except Exception:
            return 0.5

    # ✅ FIX 1 — compatibility with router
    def get_agent_score(self, agent):
        return self.score_agent(agent)

    def score_agent_for_task(self, agent, task_type):
        try:
            tmem = self.task_memory.get(task_type)

            if not tmem:
                return self.score_agent(agent)

            stats = tmem.get(agent)

            if not stats:
                return self.score_agent(agent)

            total = stats["success"] + stats["fail"]
            if total == 0:
                return 0.5

            return stats["success"] / total

        except Exception:
            return 0.5

    def best_combo(self):
        try:
            best = None
            best_score = -1

            for combo in self.combo_memory:
                score = self.score_combo(combo)
                if score > best_score:
                    best_score = score
                    best = combo

            return list(best) if best else []

        except Exception:
            return []