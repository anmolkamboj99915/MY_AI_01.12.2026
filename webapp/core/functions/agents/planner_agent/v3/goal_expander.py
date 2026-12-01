from core.functions.logging.logger import log_info, log_error


class GoalExpander:
    """
    Minimal safe Goal Expander
    Expands goal into structured steps (fallback mode)
    """

    def __init__(self):
        pass

    def expand(self, goal_data):
        try:
            if not isinstance(goal_data, dict):
                return [{
                    "step": 1,
                    "description": "core system design",
                    "status": "pending",
                    "type": "fallback",
                    "depends_on": []
                }]

            # ✅ FIX: support BOTH keys (CRITICAL)
            goal_text = goal_data.get("goal") or goal_data.get("title") or ""

            if not isinstance(goal_text, str):
                return [{
                    "step": 1,
                    "description": "core system design",
                    "status": "pending",
                    "type": "fallback",
                    "depends_on": []
                }]

            goal_text = goal_text.strip()

            if not goal_text:
                return [{
                    "step": 1,
                    "description": "core system design",
                    "status": "pending",
                    "type": "fallback",
                    "depends_on": []
                }]

            # ✅ FIX: safe truncation
            if len(goal_text) > 300:
                trimmed = goal_text[:300]
                goal_text = trimmed.rsplit(" ", 1)[0] if " " in trimmed else trimmed

            # ✅ FIX: preserve compatibility + upgrade structure
            steps = [
                {
                    "step": 1,
                    "description": goal_text,
                    "status": "pending",
                    "type": "core",
                    "depends_on": []
                },
                {
                    "step": 2,
                    "description": f"Understand goal: {goal_text}",
                    "status": "pending",
                    "type": "analysis",
                    "depends_on": [0]
                },
                {
                    "step": 3,
                    "description": f"Plan implementation for: {goal_text}",
                    "status": "pending",
                    "type": "planning",
                    "depends_on": [1]
                },
                {
                    "step": 4,
                    "description": f"Design system architecture for: {goal_text}",
                    "status": "pending",
                    "type": "design",
                    "depends_on": [2]
                },
                {
                    "step": 5,
                    "description": f"Implement core features for: {goal_text}",
                    "status": "pending",
                    "type": "development",
                    "depends_on": [3]
                },
                {
                    "step": 6,
                    "description": f"Execute and validate: {goal_text}",
                    "status": "pending",
                    "type": "execution",
                    "depends_on": [4]
                },
                {
                    "step": 7,
                    "description": f"Test and validate system for: {goal_text}",
                    "status": "pending",
                    "type": "testing",
                    "depends_on": [5]
                }
            ]

            log_info(f"[GOAL_EXPANDER] Expanded goal → {goal_text}")

            return steps

        except Exception as e:
            log_error(f"[GOAL_EXPANDER] Expansion failed → {e}")
            return [{
                "step": 1,
                "description": "core system design",
                "status": "pending",
                "type": "fallback",
                "depends_on": []
            }]
            