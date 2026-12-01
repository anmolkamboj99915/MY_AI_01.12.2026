from core.functions.logging.logger import log_info, log_error


class SelfAwareness:
    """
    SELF AWARENESS ENGINE

    PURPOSE:
    - Monitor system performance
    - Detect stagnation and failure patterns
    - Provide meta-signals for adaptation

    DESIGN:
    - Lightweight
    - In-memory tracking
    - Safe (no side-effects)
    """

    def __init__(self):
        self._history = []

    # =========================
    # RECORD EXECUTION RESULT
    # =========================

    def record(self, success):
        try:
            self._history.append(bool(success))

            # limit size
            if len(self._history) > 50:
                self._history = self._history[-50:]

        except Exception as e:
            log_error(f"[AWARENESS] Record failed → {e}")

    # =========================
    # ANALYZE STATE
    # =========================

    def analyze(self):
        try:
            if not self._history:
                return self._default()

            total = len(self._history)
            success_count = sum(1 for x in self._history if x)
            fail_count = total - success_count

            failure_ratio = fail_count / total

            # ---- DETECT HIGH FAILURE ----
            high_failure = failure_ratio > 0.6

            # ---- DETECT STAGNATION ----
            stagnation = self._detect_stagnation()

            confidence = self._compute_confidence(success_count, total)

            result = {
                "stagnation": stagnation,
                "high_failure": high_failure,
                "confidence": confidence
            }

            log_info(f"[AWARENESS] State → {result}")

            return result

        except Exception as e:
            log_error(f"[AWARENESS] Analysis failed → {e}")
            return self._default()

    # =========================
    # STAGNATION DETECTION
    # =========================

    def _detect_stagnation(self):
        try:
            if len(self._history) < 5:
                return False

            # last 5 executions all failed
            recent = self._history[-5:]
            return all(not x for x in recent)

        except Exception:
            return False

    # =========================
    # CONFIDENCE
    # =========================

    def _compute_confidence(self, success, total):
        try:
            if total == 0:
                return 0.0

            return round(success / total, 3)

        except Exception:
            return 0.0

    # =========================
    # DEFAULT
    # =========================

    def _default(self):
        return {
            "stagnation": False,
            "high_failure": False,
            "confidence": 0.0
        }
        
        