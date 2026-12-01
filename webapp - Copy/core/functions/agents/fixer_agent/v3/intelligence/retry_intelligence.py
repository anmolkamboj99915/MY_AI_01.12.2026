class RetryIntelligence:
    """
    Adaptive retry controller.
    """

    MAX_ATTEMPTS = 3

    def should_retry(self, attempt, last_failure_reason):
        try:
            if not isinstance(attempt, int):
                return False

            # 🔒 correct boundary (preserve original contract)
            if attempt > self.MAX_ATTEMPTS:
                return False

            reason = (
                str(last_failure_reason or "")
                .lower()
                .replace("-", "_")
                .replace(" ", "_")
                .strip()
            )

            # 🔒 repeated unknown failures → stop early
            if reason in ("", "unknown"):
                return attempt < 2

            # 🔒 no-effect fixes → stop immediately
            if "no_change" in reason or "no_effect" in reason:
                return False

            # 🔹 grouped retry-allowed reasons
            retry_allowed = any(x in reason for x in [
                "syntax",
                "indent",
                "test",
                "regression",
                "validation",
                "timeout",
                "runtime_exception",
                "runtime_failure",
                "crash",
                "semantic",
                "score",
                "semantic_change"
            ])

            if retry_allowed:
                return attempt < self.MAX_ATTEMPTS

            # 🔹 default fallback
            return attempt < self.MAX_ATTEMPTS

        except Exception:
            return False