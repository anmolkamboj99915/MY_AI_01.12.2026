from core.functions.logging.logger import log_info, log_error


class StrategyEvolver:
    """
    STRATEGY EVOLVER

    PURPOSE:
    - Learn from execution outcomes
    - Adjust system behavior over time

    DESIGN:
    - Lightweight
    - In-memory
    - Safe (never breaks flow)
    """

    def __init__(self):
        self._history = []

    # =========================
    # RECORD EXECUTION RESULT
    # =========================

    def record(self, task, success):
        try:
            if not isinstance(task, dict):
                return

            task_type = task.get("type")
            if not isinstance(task_type, str) or not task_type.strip():
                return

            self._history.append({
                "type": task_type.strip(),
                "action": str(task.get("action") or ""),
                "success": bool(success)
            })

            # keep bounded history
            if len(self._history) > 100:
                self._history = self._history[-100:]

        except Exception as e:
            log_error(f"[STRATEGY] Record failed → {e}")

    # =========================
    # BUILD STRATEGY SIGNALS
    # =========================

    def evolve(self):
        try:
            if not self._history:
                return self._default()

            stats = {}

            for item in self._history:
                t = item["type"]
                if t not in stats:
                    stats[t] = {"success": 0, "fail": 0}

                if item["success"]:
                    stats[t]["success"] += 1
                else:
                    stats[t]["fail"] += 1

            boost = []
            penalize = []

            for t, data in stats.items():
                total = data["success"] + data["fail"]
                if total < 3:
                    continue

                ratio = data["success"] / total

                if ratio > 0.7:
                    boost.append(t)
                elif ratio < 0.3:
                    penalize.append(t)

            result = {
                "boost_types": boost,
                "penalize_types": penalize,
                "confidence": self._compute_confidence(stats)
            }

            log_info(f"[STRATEGY] Evolved → {result}")

            return result

        except Exception as e:
            log_error(f"[STRATEGY] Evolution failed → {e}")
            return self._default()

    # =========================
    # CONFIDENCE
    # =========================

    def _compute_confidence(self, stats):
        try:
            total = sum(
                (v["success"] + v["fail"])
                for v in stats.values()
            )

            if total == 0:
                return 0.0

            return min(total / 50.0, 1.0)

        except Exception:
            return 0.0

    # =========================
    # DEFAULT
    # =========================

    def _default(self):
        return {
            "boost_types": [],
            "penalize_types": [],
            "confidence": 0.0
        }