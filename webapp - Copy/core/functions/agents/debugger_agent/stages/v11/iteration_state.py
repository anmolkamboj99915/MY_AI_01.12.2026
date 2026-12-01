from copy import deepcopy


class IterationState:
    """
    Stage-11: Iteration State Tracker

    Tracks debugging loop progress across iterations.

    Stores:
    - errors
    - fixes
    - test results
    - diff summary (future use)
    """

    def __init__(self, errors=None, fixes=None, tests_failed=0, diff_summary=None):
        self.errors = self._safe_list(errors)
        self.fixes = self._safe_list(fixes)
        self.tests_failed = self._safe_int(tests_failed)
        self.diff_summary = diff_summary if isinstance(diff_summary, dict) else {}

    # -----------------------------
    # Core Metrics
    # -----------------------------

    def error_count(self):
        return len(self.errors)

    def fix_count(self):
        return len(self.fixes)

    def has_errors(self):
        return self.error_count() > 0

    def has_test_failures(self):
        return self.tests_failed > 0

    def is_clean(self):
        return not self.has_errors() and not self.has_test_failures()

    # -----------------------------
    # Comparison Logic
    # -----------------------------

    def compare(self, other_state):
        """
        Compare current state with previous iteration

        Returns:
        {
            "status": "better" | "worse" | "no_change" | "mixed",
            "error_delta": int,
            "test_delta": int
        }
        """
        if not isinstance(other_state, IterationState):
            return self._safe_result()

        error_delta = self.error_count() - other_state.error_count()
        test_delta = self.tests_failed - other_state.tests_failed

        improved = (error_delta < 0) or (test_delta < 0)
        degraded = (error_delta > 0) or (test_delta > 0)

        if improved and not degraded:
            status = "better"
        elif degraded and not improved:
            status = "worse"
        elif improved and degraded:
            status = "mixed"
        else:
            status = "no_change"

        return {
            "status": status,
            "error_delta": error_delta,
            "test_delta": test_delta
        }

    # -----------------------------
    # Snapshot
    # -----------------------------

    def to_dict(self):
        return {
            "errors": deepcopy(self.errors),
            "fixes": deepcopy(self.fixes),
            "tests_failed": self.tests_failed,
            "diff_summary": deepcopy(self.diff_summary)
        }

    # -----------------------------
    # Internal Safety Helpers
    # -----------------------------

    def _safe_list(self, value):
        if isinstance(value, list):
            return value
        return []

    def _safe_int(self, value):
        try:
            return int(value)
        except Exception:
            return 0

    def _safe_result(self):
        return {
            "status": "unknown",
            "error_delta": 0,
            "test_delta": 0
        }