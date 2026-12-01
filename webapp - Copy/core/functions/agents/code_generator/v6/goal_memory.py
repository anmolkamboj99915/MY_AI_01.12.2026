from core.functions.logging.logger import log_info, log_error
import threading
import uuid


class GoalMemory:
    """
    GOAL MEMORY ENGINE

    PURPOSE:
    - Store long-term system goals
    - Track progress over time
    - Provide prioritized goals to planner
    """

    def __init__(self):
        self._goals = {}
        self._lock = threading.Lock()


    def _normalize_priority(self, value):
        try:
            if isinstance(value, str):
                v = value.lower()
                if v in ("high", "medium", "low"):
                    return v

            value = float(value)

            if value >= 0.7:
                return "high"
            elif value >= 0.4:
                return "medium"
            else:
                return "low"

        except Exception:
            return "low"
        
    # =========================
    # ADD GOAL
    # =========================

    def add_goal(self, description, priority=1.0):
        try:
            goal_id = str(uuid.uuid4())

            with self._lock:
                self._goals[goal_id] = {
                    "id": goal_id,
                    "description": str(description),
                    "priority": self._normalize_priority(priority),
                    "progress": 0.0,
                    "status": "active",

                    # SYSTEM COMPATIBILITY
                    "type": "long_term_goal",
                    "project": {},
                    "context": {}
                }

            log_info(f"[GOAL_MEMORY] Added → {description}")
            return goal_id

        except Exception as e:
            log_error(f"[GOAL_MEMORY] Add failed → {e}")
            return None

    # =========================
    # UPDATE PROGRESS
    # =========================

    def update_progress(self, goal_id, progress):
        try:
            with self._lock:
                if goal_id not in self._goals:
                    return False

                goal = self._goals[goal_id]

                goal["progress"] = max(0.0, min(1.0, float(progress)))

                if goal["progress"] >= 1.0:
                    goal["status"] = "completed"

            return True

        except Exception as e:
            log_error(f"[GOAL_MEMORY] Update failed → {e}")
            return False

    # =========================
    # GET ACTIVE GOALS
    # =========================

    def get_active_goals(self):
        try:
            with self._lock:
                goals = [
                    g for g in self._goals.values()
                    if g["status"] == "active"
                ]

            # sort by priority
            priority_map = {"high": 3, "medium": 2, "low": 1}

            goals.sort(
                key=lambda x: priority_map.get(x.get("priority"), 1),
                reverse=True
            )

            return goals

        except Exception as e:
            log_error(f"[GOAL_MEMORY] Fetch failed → {e}")
            return []

    # =========================
    # REMOVE COMPLETED
    # =========================

    def cleanup(self):
        try:
            with self._lock:
                self._goals = {
                    k: v for k, v in self._goals.items()
                    if v["status"] != "completed"
                }

            log_info("[GOAL_MEMORY] Cleanup complete")

        except Exception as e:
            log_error(f"[GOAL_MEMORY] Cleanup failed → {e}")

    # =========================
    # DEBUG / STATE
    # =========================

    def get_state(self):
        try:
            with self._lock:
                return list(self._goals.values())
        except Exception:
            return []