from core.functions.logging.logger import log_error


class LoopController:
    """
    Stage-15: Loop Controller
    """

    def decide(self, current_state, history, failure_patterns=None, iteration=0, max_iterations=3):
        try:
            if not isinstance(history, list):
                return self._stop("invalid_history")

            if current_state is None:
                return self._stop("no_state")

            if iteration >= max_iterations:
                return self._stop("max_iterations_reached")

            if self._is_clean(current_state):
                return self._stop("system_stable")

            if isinstance(failure_patterns, dict):
                if failure_patterns.get("regression"):
                    return self._stop("regression_detected")

                if failure_patterns.get("stagnation"):
                    return self._stop("no_progress")

                if failure_patterns.get("repeated_errors"):
                    if iteration >= 1:
                        return self._stop("repeated_failures")

            if len(history) >= 2:
                prev = history[-2]
                curr = history[-1]

                prev_errors = self._count_errors(prev)
                curr_errors = self._count_errors(curr)

                if curr_errors > prev_errors:
                    return self._stop("degrading")

                if curr_errors == prev_errors and iteration >= 1:
                    return self._stop("no_improvement")

            return {
                "action": "continue",
                "reason": "progressing"
            }

        except Exception as e:
            log_error(f"[LOOP_CONTROLLER] Failed → {e}")
            return self._stop("exception")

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

    def _stop(self, reason):
        return {
            "action": "stop",
            "reason": reason
        }

    # -----------------------------
    # Safe int helper
    # -----------------------------
    def _to_int(self, value, default=0):
        try:
            return int(value)
        except Exception:
            return default