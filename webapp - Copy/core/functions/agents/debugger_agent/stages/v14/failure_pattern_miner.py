from core.functions.logging.logger import log_error


class FailurePatternMiner:
    """
    Stage-14: Failure Pattern Miner
    """

    def analyze(self, history):
        try:
            if not isinstance(history, list) or not history:
                return self._fallback()

            error_counter = {}
            previous_error_count = None

            stagnation = False
            regression = False

            for state in history:
                if not isinstance(state, dict):
                    continue

                errors = state.get("errors", [])
                current_count = len(errors) if isinstance(errors, list) else 0

                for err in errors:
                    msg = self._extract_message(err)
                    if not msg:
                        continue

                    key = msg.lower().strip()
                    error_counter[key] = error_counter.get(key, 0) + 1

                # FIXED LOGIC
                if previous_error_count is not None:
                    if current_count < previous_error_count:
                        stagnation = False
                    elif current_count > previous_error_count:
                        regression = True
                    else:
                        stagnation = True

                previous_error_count = current_count

            repeated_errors = [
                err for err, count in error_counter.items()
                if count >= 2
            ]

            return {
                "repeated_errors": repeated_errors[:10],
                "stagnation": stagnation,
                "regression": regression,
                "signals": {
                    "unique_errors": len(error_counter),
                    "repeated_count": len(repeated_errors),
                    "iterations": len(history)
                }
            }

        except Exception as e:
            log_error(f"[FAILURE_PATTERN_MINER] Failed → {e}")
            return self._fallback()

    def _extract_message(self, err):
        try:
            if isinstance(err, dict):
                msg = err.get("message") or err.get("error")
                if isinstance(msg, str):
                    return msg.strip()
            elif isinstance(err, str):
                return err.strip()
        except Exception:
            return ""
        return ""

    def _fallback(self):
        return {
            "repeated_errors": [],
            "stagnation": False,
            "regression": False,
            "signals": {}
        }