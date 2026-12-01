class FailureAnalyzer:
    """
    Understands WHY fixes failed and prepares retry context.
    """

    MAX_HISTORY = 50

    def __init__(self):
        self.history = []

    def analyze(self, error_context, failure_reasons):
        if not isinstance(failure_reasons, dict):
            failure_reasons = {}

        error_context = str(error_context or "").lower().strip()

        signals = {
            "syntax_issue": False,
            "test_failure": False,
            "runtime_failure": False,
            "semantic_issue": False,
            "unknown": False
        }

        collected_reasons = []

        for _, reason in failure_reasons.items():

            # 🔥 FIX 1 — normalize list + str
            if isinstance(reason, list):
                reasons_iter = reason
            else:
                reasons_iter = [reason]

            for r in reasons_iter:
                reason_str = str(r or "").lower().strip()
                if not reason_str:
                    continue

                collected_reasons.append(reason_str)

                # 🔥 FIX 2 — independent checks (NOT elif)
                if "syntax" in reason_str or "indent" in reason_str:
                    signals["syntax_issue"] = True

                if "test" in reason_str:
                    signals["test_failure"] = True

                if any(x in reason_str for x in ["timeout", "runtime", "sandbox"]):
                    signals["runtime_failure"] = True

                if any(x in reason_str for x in ["semantic", "score"]):
                    signals["semantic_issue"] = True

        # 🔥 FIX 3 — only mark unknown if NOTHING detected
        if not any([
            signals["syntax_issue"],
            signals["test_failure"],
            signals["runtime_failure"],
            signals["semantic_issue"]
        ]):
            if error_context:
                if "syntax" in error_context:
                    signals["syntax_issue"] = True
                elif "test" in error_context:
                    signals["test_failure"] = True
                elif "type" in error_context or "logic" in error_context:
                    signals["semantic_issue"] = True
                else:
                    signals["unknown"] = True
            else:
                signals["unknown"] = True

        retry_strategy = self._decide_strategy(signals)

        context = {
            "signals": signals,
            "strategy": retry_strategy,
            "reasons": collected_reasons[:10]
        }

        self._record(context)

        return context

    def _decide_strategy(self, signals):

        if signals.get("syntax_issue"):
            return "syntax_priority"

        if signals.get("runtime_failure"):
            return "safe_execution"

        if signals.get("test_failure"):
            return "logic_fix"

        if signals.get("semantic_issue"):
            return "semantic_alignment"

        return "exploratory"

    def _record(self, context):
        try:
            self.history.append(context)
            if len(self.history) > self.MAX_HISTORY:
                self.history = self.history[-self.MAX_HISTORY:]
        except Exception:
            pass

    def recent_patterns(self):
        try:
            return [h.get("strategy") for h in self.history[-10:]]
        except Exception:
            return []