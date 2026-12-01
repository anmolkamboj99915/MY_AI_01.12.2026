class AdaptiveValidator:
    """
    Self-improving validation controller.
    """

    MIN_THRESHOLD = 0.1
    MAX_THRESHOLD = 0.9

    def __init__(self):
        self.success_count = 0
        self.failure_count = 0
        self.semantic_threshold = 0.5

    def record(self, validation_result, semantic_score):
        try:
            # extract success flag
            if isinstance(validation_result, dict):
                is_success = validation_result.get("success") is True
            else:
                is_success = bool(validation_result)

            # normalize semantic score safely
            try:
                semantic_score = float(semantic_score)
                semantic_score = max(0.0, min(1.0, semantic_score))
            except Exception:
                # 🔒 do not bias system on invalid input
                return

            total = self.success_count + self.failure_count

            # 🔥 adaptive step size
            if total < 10:
                step = 0.05   # fast learning phase
            elif total < 50:
                step = 0.03   # medium
            else:
                step = 0.01   # stable phase

            if is_success:
                self.success_count += 1

                if semantic_score < self.semantic_threshold:
                    self.semantic_threshold = max(
                        self.MIN_THRESHOLD,
                        self.semantic_threshold - step
                    )
            else:
                self.failure_count += 1

                self.semantic_threshold = min(
                    self.MAX_THRESHOLD,
                    self.semantic_threshold + step
                )

        except Exception:
            pass

    def get_threshold(self):
        return self.semantic_threshold

    def stats(self):
        total = self.success_count + self.failure_count
        return {
            "success": self.success_count,
            "failure": self.failure_count,
            "total": total,
            "threshold": self.semantic_threshold
        }