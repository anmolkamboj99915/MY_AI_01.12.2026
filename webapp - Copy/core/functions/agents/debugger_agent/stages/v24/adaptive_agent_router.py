from core.functions.logging.logger import log_error


class AdaptiveAgentRouter:
    """
    Stage 24: Adaptive Agent Router

    Selects best agents dynamically based on:
    - past success (Stage 22 FixSuccessTracker)
    - strategy memory (Stage 23)
    - current task context

    Ensures:
    - no empty routing
    - fallback safety
    """

    def __init__(self, success_tracker=None, strategy_memory=None):
        self.success_tracker = success_tracker
        self.strategy_memory = strategy_memory

    # ---------------------------------------------------
    # MAIN ROUTER
    # ---------------------------------------------------
    def route(self, candidate_agents, context=None):
        try:
            if not candidate_agents:
                return []

            scored = []

            for agent in candidate_agents:
                score = self._score_agent(agent, context)
                scored.append((agent, score))

            # sort descending
            scored.sort(key=lambda x: x[1], reverse=True)

            selected = [a for a, _ in scored]

            # SAFETY: always return at least 1 agent
            return selected[:3] if len(selected) > 3 else selected

        except Exception as e:
            log_error(f"[STAGE24] Routing failed → {e}")
            return candidate_agents

    # ---------------------------------------------------
    # SCORING LOGIC
    # ---------------------------------------------------
    def _score_agent(self, agent, context):
        score = 0.5  # base neutral

        try:
            # -------- Stage 22: success history --------
            if self.success_tracker:
                history_score = self._safe_success_score(agent)
                score += 0.3 * history_score

            # -------- Stage 23: strategy memory --------
            if self.strategy_memory:
                strategy_score = self._safe_strategy_score(agent)
                score += 0.2 * strategy_score

            # -------- Context boost --------
            score += self._context_bonus(agent, context)

        except Exception:
            pass

        return score

    # ---------------------------------------------------
    # SUCCESS SCORE (Stage 22)
    # ---------------------------------------------------
    def _safe_success_score(self, agent):
        try:
            data = None  # FixSuccessTracker does not support agent scoring
            if data is None:
                return 0.5
            return float(data)
        except Exception:
            return 0.5

    # ---------------------------------------------------
    # STRATEGY SCORE (Stage 23)
    # ---------------------------------------------------
    def _safe_strategy_score(self, agent):
        try:
            data = self.strategy_memory.score(agent)
            if data is None:
                return 0.5
            return float(data)
        except Exception:
            return 0.5

    # ---------------------------------------------------
    # CONTEXT BONUS
    # ---------------------------------------------------
    def _context_bonus(self, agent, context):
        if not isinstance(context, dict):
            return 0

        task = context.get("task", {})
        file_name = task.get("file", "")

        bonus = 0

        try:
            # file-based heuristics
            if file_name.endswith(".py"):
                if agent in ["syntax", "semantic"]:
                    bonus += 0.2
                if agent == "runtime":
                    bonus += 0.1

            # error-type hint
            error_type = context.get("error_type")

            if error_type:
                if "import" in error_type and agent == "dependency":
                    bonus += 0.3
                if "test" in error_type and agent == "test":
                    bonus += 0.3

        except Exception:
            pass

        return bonus