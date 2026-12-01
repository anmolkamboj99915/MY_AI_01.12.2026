from core.functions.logging.logger import log_info, log_error
import time


class ArchitectureEvolver:
    """
    Stage-7 Architecture Evolver (God Mode Core)

    Purpose:
    - Analyze system performance
    - Suggest structural upgrades
    - Enable SAFE self-modification (no breaking system)

    VERY IMPORTANT:
    - NEVER directly modifies files
    - ONLY suggests changes
    """

    def __init__(self):
        self._history = []
        self._max_history = 50

    # ---------------------------
    # SAFETY HELPERS
    # ---------------------------

    def _safe_dict(self, data):
        return data if isinstance(data, dict) else {}

    def _safe_list(self, data):
        if isinstance(data, (list, tuple, set)):
            return list(data)
        return []

    def _safe_str(self, value):
        try:
            return str(value or "").strip()
        except Exception:
            return ""

    # ---------------------------
    # MAIN ENTRY
    # ---------------------------

    def analyze(self, system_state):
        """
        Analyze overall system performance
        """

        try:
            system_state = self._safe_dict(system_state)

            results = self._safe_list(system_state.get("results", []))
            metrics = self._compute_metrics(results)

            suggestions = self._generate_suggestions(metrics)

            self._store_history(metrics)

            log_info(f"[ARCH_EVOLVER] Analysis complete → {len(suggestions)} suggestions")

            return {
                "metrics": metrics,
                "suggestions": suggestions
            }

        except Exception as e:
            log_error(f"[ARCH_EVOLVER] Analysis failed → {e}")
            return {"metrics": {}, "suggestions": []}

    # ---------------------------
    # METRICS
    # ---------------------------

    def _compute_metrics(self, results):
        try:
            total = len(results)
            success = 0
            failures = 0
            low_quality = 0

            for r in results:
                if not isinstance(r, dict):
                    continue

                if r.get("success") is True:
                    success += 1
                else:
                    failures += 1

                score = r.get("score")
                if isinstance(score, (int, float)) and score < 60:
                    low_quality += 1

            return {
                "total": total,
                "success": success,
                "failures": failures,
                "low_quality": low_quality,
                "success_rate": (success / total) if total else 0
            }

        except Exception as e:
            log_error(f"[ARCH_EVOLVER] Metrics failed → {e}")
            return {}

    # ---------------------------
    # SUGGESTIONS ENGINE
    # ---------------------------

    def _generate_suggestions(self, metrics):
        try:
            suggestions = []

            failure_rate = 1 - metrics.get("success_rate", 0)
            low_quality = metrics.get("low_quality", 0)

            # ---------------------------
            # FAILURE-BASED
            # ---------------------------
            if failure_rate > 0.4:
                suggestions.append({
                    "type": "system_fix",
                    "action": "increase_retry_logic",
                    "priority": "high"
                })

            # ---------------------------
            # QUALITY-BASED
            # ---------------------------
            if low_quality > 3:
                suggestions.append({
                    "type": "quality_upgrade",
                    "action": "improve_prompting",
                    "priority": "high"
                })

            # ---------------------------
            # PERFORMANCE
            # ---------------------------
            if metrics.get("total", 0) > 20 and failure_rate < 0.2:
                suggestions.append({
                    "type": "scaling",
                    "action": "increase_parallelism",
                    "priority": "medium"
                })

            # ---------------------------
            # STABILITY
            # ---------------------------
            if failure_rate < 0.1:
                suggestions.append({
                    "type": "optimization",
                    "action": "reduce_retries",
                    "priority": "low"
                })

            return suggestions

        except Exception as e:
            log_error(f"[ARCH_EVOLVER] Suggestion generation failed → {e}")
            return []

    # ---------------------------
    # HISTORY (LEARNING)
    # ---------------------------

    def _store_history(self, metrics):
        try:
            entry = {
                "metrics": metrics,
                "timestamp": time.time()
            }

            self._history.append(entry)

            if len(self._history) > self._max_history:
                self._history.pop(0)

        except Exception as e:
            log_error(f"[ARCH_EVOLVER] History failed → {e}")

    def get_trend(self):
        """
        Returns performance trend
        """

        try:
            if len(self._history) < 2:
                return "stable"

            last = self._history[-1]["metrics"]
            prev = self._history[-2]["metrics"]

            if last.get("success_rate", 0) > prev.get("success_rate", 0):
                return "improving"

            if last.get("success_rate", 0) < prev.get("success_rate", 0):
                return "declining"

            return "stable"

        except Exception:
            return "unknown"