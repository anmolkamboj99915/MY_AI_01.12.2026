from core.functions.logging.logger import log_error


class PatchRanker:
    """
    Stage-13: Patch Ranking Engine
    """

    def rank(self, fixes):
        try:
            if not isinstance(fixes, list):
                return []

            ranked = []

            for fix in fixes:
                if not isinstance(fix, dict):
                    continue

                score = self._compute_score(fix)

                new_fix = dict(fix)
                new_fix["rank_score"] = score

                ranked.append(new_fix)

            ranked.sort(key=lambda x: x.get("rank_score", 0), reverse=True)

            return ranked

        except Exception as e:
            log_error(f"[PATCH_RANKER] Failed → {e}")
            return fixes if isinstance(fixes, list) else []

    # -------------------------------------------------
    # Core Scoring Logic
    # -------------------------------------------------

    def _compute_score(self, fix):
        try:
            # FIXED: safe int conversion
            base = self._to_int(fix.get("confidence", 50), 50)

            diff = fix.get("diff_score") or {}
            impact = fix.get("impact") or {}

            # FIXED: safe int conversion
            diff_score = self._to_int(diff.get("score", 50), 50)

            raw_impact = impact.get("impact")
            impact_level = raw_impact.lower() if isinstance(raw_impact, str) else "low"

            raw_risk = impact.get("risk_level")
            risk = raw_risk.lower() if isinstance(raw_risk, str) else "low"

            meaningful = bool(impact.get("meaningful", False))

            score = base

            score += int(diff_score * 0.4)

            if impact_level == "high":
                score += 20
            elif impact_level == "medium":
                score += 10
            else:
                score += 2

            if meaningful:
                score += 15
            else:
                score -= 10

            if risk == "high":
                score -= 25
            elif risk == "medium":
                score -= 10

            fix_code = str(fix.get("fix") or "").strip().lower()

            if len(fix_code) < 10:
                score -= 10

            if any(k in fix_code for k in [
                "review", "fix manually", "check code"
            ]):
                score -= 20

            score = max(0, min(100, score))

            return score

        except Exception as e:
            log_error(f"[PATCH_RANKER] Score compute failed → {e}")
            return 0

    def _to_int(self, value, default=0):
        try:
            return int(value)
        except Exception:
            return default