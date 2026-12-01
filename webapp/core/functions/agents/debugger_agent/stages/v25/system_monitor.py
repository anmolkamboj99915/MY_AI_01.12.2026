from core.functions.logging.logger import log_error


class SystemMonitor:

    def evaluate(self, errors, fixes):
        try:
            error_count = self._count(errors)
            fix_count = self._count(fixes)

            success_rate = self._compute_success_rate(error_count, fix_count)
            avg_confidence = self._avg_confidence(fixes)

            health = self._health_status(error_count, fix_count)
            risk = self._risk_level(error_count, fixes)

            return {
                "error_count": error_count,
                "fix_count": fix_count,
                "success_rate": success_rate,
                "avg_confidence": avg_confidence,
                "health": health,
                "risk_level": risk
            }

        except Exception as e:
            log_error(f"[STAGE25] System monitor failed → {e}")
            return self._safe_default()

    def _count(self, items):
        try:
            if isinstance(items, list):
                return len(items)
            return 0
        except Exception:
            return 0

    def _compute_success_rate(self, error_count, fix_count):
        try:
            if error_count == 0:
                return 1.0

            if fix_count == 0:
                return 0.0

            ratio = fix_count / (error_count + fix_count)
            return max(0.0, min(1.0, ratio))

        except Exception:
            return 0.0

    def _avg_confidence(self, fixes):
        try:
            if not isinstance(fixes, list) or not fixes:
                return 0

            values = [
                f.get("confidence", 0)
                for f in fixes
                if isinstance(f, dict)
            ]

            if not values:
                return 0

            return sum(values) / len(values)

        except Exception:
            return 0

    def _health_status(self, error_count, fix_count):
        try:
            if error_count == 0:
                return "healthy"

            if error_count < 5:
                return "minor_issues"

            if error_count < 15:
                return "degrading"

            return "critical"

        except Exception:
            return "unknown"

    def _risk_level(self, error_count, fixes):
        try:
            high_risk = 0

            if isinstance(fixes, list):
                for f in fixes:
                    if not isinstance(f, dict):
                        continue

                    risk_val = f.get("risk_score", f.get("risk", 0))

                    if isinstance(risk_val, (int, float)) and risk_val > 0.7:
                        high_risk += 1

            if high_risk > 3:
                return "high"

            if error_count > 10:
                return "medium"

            return "low"

        except Exception:
            return "unknown"

    def _safe_default(self):
        return {
            "error_count": 0,
            "fix_count": 0,
            "success_rate": 0.0,
            "avg_confidence": 0,
            "health": "unknown",
            "risk_level": "unknown"
        }