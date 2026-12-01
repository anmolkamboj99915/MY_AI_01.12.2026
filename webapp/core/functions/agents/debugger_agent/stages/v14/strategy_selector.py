from core.functions.logging.logger import log_error


class StrategySelector:
    """
    Stage-14: Strategy Selection Engine
    """

    def select(self, ranked_fixes, iteration=0, history=None):
        try:
            if not isinstance(ranked_fixes, list):
                return self._fallback()

            history = history if isinstance(history, list) else []

            if not ranked_fixes:
                return "stop"

            best_fix = ranked_fixes[0]

            impact = best_fix.get("impact") or {}
            diff = best_fix.get("diff_score") or {}

            # FIXED NORMALIZATION
            raw_impact = impact.get("impact")
            impact_level = raw_impact.lower() if isinstance(raw_impact, str) else "low"

            raw_risk = impact.get("risk_level")
            risk = raw_risk.lower() if isinstance(raw_risk, str) else "low"

            meaningful = bool(impact.get("meaningful", False))

            # FIXED SAFE INT
            score = self._to_int(best_fix.get("rank_score", 0), 0)

            if score >= 85 and meaningful and risk == "low":
                return "apply_best_fix"

            if risk == "high":
                return "safe_mode"

            if not meaningful or score < 40:
                return "try_alternative"

            if 40 <= score < 70:
                return "reduce_scope"

            if iteration >= 2:
                return "apply_best_fix"

            return "apply_best_fix"

        except Exception as e:
            log_error(f"[STRATEGY_SELECTOR] Failed → {e}")
            return self._fallback()

    def _fallback(self):
        return "apply_best_fix"

    # -----------------------------
    # Safe int helper
    # -----------------------------
    def _to_int(self, value, default=0):
        try:
            return int(value)
        except Exception:
            return default