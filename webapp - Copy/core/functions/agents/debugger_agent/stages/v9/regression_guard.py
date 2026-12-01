from core.functions.logging.logger import log_error


class RegressionGuard:
    """
    Stage-9: Regression Protection System

    Detects if a patch made things worse
    """

    def evaluate(self, before, after):
        """
        Compare before vs after state

        before / after:
        {
            "errors": [...],
            "tests_failed": int
        }
        """

        try:
            if not isinstance(before, dict) or not isinstance(after, dict):
                return self._safe()

            # ✅ FIX: ensure safe numeric extraction
            before_errors = len(before.get("errors") or [])
            after_errors = len(after.get("errors") or [])

            before_tests = before.get("tests_failed")
            after_tests = after.get("tests_failed")

            try:
                before_tests = int(before_tests or 0)
            except Exception:
                before_tests = 0

            try:
                after_tests = int(after_tests or 0)
            except Exception:
                after_tests = 0

            # ---- Evaluate ----
            degraded = False
            improved = False

            if after_errors > before_errors:
                degraded = True
            elif after_errors < before_errors:
                improved = True

            if after_tests > before_tests:
                degraded = True
            elif after_tests < before_tests:
                improved = True

            return {
                "status": self._status(degraded, improved),
                "before": {
                    "errors": before_errors,
                    "tests_failed": before_tests
                },
                "after": {
                    "errors": after_errors,
                    "tests_failed": after_tests
                }
            }

        except Exception as e:
            log_error(f"[REGRESSION_GUARD] Failed → {e}")
            return self._safe()

    def _status(self, degraded, improved):
        if degraded and not improved:
            return "worse"
        if improved and not degraded:
            return "better"
        if improved and degraded:
            return "mixed"
        return "no_change"

    def _safe(self):
        return {
            "status": "unknown",
            "before": {},
            "after": {}
        }