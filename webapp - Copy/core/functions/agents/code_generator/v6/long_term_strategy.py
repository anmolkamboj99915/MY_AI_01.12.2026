from core.functions.logging.logger import log_info, log_error


class LongTermStrategy:
    """
    LONG TERM STRATEGY ENGINE

    PURPOSE:
    - Convert goals into strategic direction
    - Adapt focus based on system state
    """

    def decide(self, goals, signals=None):
        try:
            signals = signals if isinstance(signals, dict) else {}
            goals = goals if isinstance(goals, list) else []

            if not goals:
                return self._default()

            # -------------------------
            # DETERMINE SYSTEM FOCUS
            # -------------------------
            if signals.get("high_failure"):
                focus = "stability"
            elif signals.get("stagnation"):
                focus = "exploration"
            else:
                focus = "growth"

            boost = []
            suppress = []

            for goal in goals:
                desc = str(goal.get("description", "")).lower()

                if focus == "stability":
                    if "fix" in desc or "improve" in desc:
                        goal_id = goal.get("id")
                        if goal_id:
                            boost.append(goal_id)
                    else:
                        goal_id = goal.get("id")
                        if goal_id:
                            suppress.append(goal_id)

                elif focus == "exploration":
                    if "new" in desc or "expand" in desc:
                        goal_id = goal.get("id")
                        if goal_id:
                            boost.append(goal_id)
                    else:
                        goal_id = goal.get("id")
                        if goal_id:
                            suppress.append(goal_id)

                elif focus == "growth":
                    if "feature" in desc or "scale" in desc:
                        goal_id = goal.get("id")
                        if goal_id:
                            boost.append(goal_id)

            result = {
                "focus": focus,
                "boost_goals": boost,
                "suppress_goals": suppress
            }

            log_info(f"[STRATEGY] Focus → {focus}")

            return result

        except Exception as e:
            log_error(f"[STRATEGY] Failed → {e}")
            return self._default()

    # =========================
    # DEFAULT
    # =========================

    def _default(self):
        return {
            "focus": "growth",
            "boost_goals": [],
            "suppress_goals": []
        }