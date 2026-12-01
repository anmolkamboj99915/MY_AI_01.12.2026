from core.functions.logging.logger import log_error


class SelfImprover:

    def propose(self, state):
        try:
            if not isinstance(state, dict):
                return []

            proposals = []

            proposals.extend(self._check_failure_rate(state))
            proposals.extend(self._check_fix_quality(state))
            proposals.extend(self._check_confidence(state))
            proposals.extend(self._check_stagnation(state))

            return self._deduplicate(proposals)

        except Exception as e:
            log_error(f"[STAGE25] Self improver failed → {e}")
            return []

    def _check_failure_rate(self, state):
        proposals = []

        try:
            success_rate = state.get("success_rate", 0)

            try:
                success_rate = float(success_rate)
                success_rate = max(0.0, min(1.0, success_rate))
            except Exception:
                success_rate = 0.0

            if success_rate < 0.3:
                proposals.append({
                    "type": "strategy_adjustment",
                    "action": "increase_exploration",
                    "reason": "low success rate"
                })

            elif success_rate > 0.85:
                proposals.append({
                    "type": "strategy_adjustment",
                    "action": "reduce_exploration",
                    "reason": "high success rate"
                })

        except Exception:
            pass

        return proposals

    def _check_fix_quality(self, state):
        proposals = []

        try:
            fix_count = state.get("fix_count", 0)
            error_count = state.get("error_count", 0)

            if fix_count == 0 and error_count > 0:
                proposals.append({
                    "type": "fix_generation",
                    "action": "improve_generation",
                    "reason": "errors exist but no fixes generated"
                })

            if fix_count > 10:
                proposals.append({
                    "type": "fix_control",
                    "action": "reduce_fix_volume",
                    "reason": "too many fixes generated"
                })

        except Exception:
            pass

        return proposals

    def _check_confidence(self, state):
        proposals = []

        try:
            avg_conf = state.get("avg_confidence", 0)

            if isinstance(avg_conf, (int, float)) and avg_conf <= 1:
                avg_conf = avg_conf * 100

            if avg_conf < 40:
                proposals.append({
                    "type": "confidence",
                    "action": "relax_threshold",
                    "reason": "low confidence fixes"
                })

            elif avg_conf > 85:
                proposals.append({
                    "type": "confidence",
                    "action": "tighten_threshold",
                    "reason": "overconfident fixes"
                })

        except Exception:
            pass

        return proposals

    def _check_stagnation(self, state):
        proposals = []

        try:
            error_count = state.get("error_count", 0)
            fix_count = state.get("fix_count", 0)

            if error_count > 0 and fix_count == 0:
                proposals.append({
                    "type": "stagnation",
                    "action": "force_exploration",
                    "reason": "system stuck without fixes"
                })

        except Exception:
            pass

        return proposals

    def _deduplicate(self, proposals):
        seen = set()
        result = []

        for p in proposals:
            if not isinstance(p, dict):
                continue

            key = (
                p.get("type"),
                p.get("action")
            )

            if key not in seen:
                seen.add(key)
                result.append(p)

        return result