from core.functions.logging.logger import log_error


class StabilityDetector:
    """
    Stage-15: Stability Detector
    """

    def is_stable(self, history, failure_patterns=None, min_stable_cycles=2):
        try:
            if not isinstance(history, list) or len(history) < min_stable_cycles:
                return False

            failure_patterns = failure_patterns if isinstance(failure_patterns, dict) else {}

            recent_states = history[-min_stable_cycles:]

            for state in recent_states:
                if not self._is_clean(state):
                    return False

            if failure_patterns.get("regression"):
                return False

            if failure_patterns.get("stagnation"):
                return False

            if failure_patterns.get("repeated_errors"):
                return False

            error_counts = [self._count_errors(s) for s in recent_states]

            if len(set(error_counts)) > 1:
                return False

            return True

        except Exception as e:
            log_error(f"[STABILITY_DETECTOR] Failed → {e}")
            return False

    # -------------------------------------------------
    # Helpers
    # -------------------------------------------------

    def _is_clean(self, state):
        try:
            if isinstance(state, dict):
                errors = state.get("errors", [])
                tests_failed = self._to_int(state.get("tests_failed", 0), 0)
            else:
                errors = getattr(state, "errors", [])
                tests_failed = self._to_int(getattr(state, "tests_failed", 0), 0)

            return (not errors) and tests_failed == 0
        except Exception:
            return False

    def _count_errors(self, state):
        try:
            if isinstance(state, dict):
                errors = state.get("errors", [])
            elif hasattr(state, "errors"):
                errors = state.errors
            else:
                errors = []

            return len(errors) if isinstance(errors, list) else 0
        except Exception:
            return 0

    # -----------------------------
    # Safe int helper
    # -----------------------------
    def _to_int(self, value, default=0):
        try:
            return int(value)
        except Exception:
            return default