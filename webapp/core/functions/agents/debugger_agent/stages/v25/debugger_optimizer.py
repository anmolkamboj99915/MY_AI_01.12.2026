from core.functions.logging.logger import log_error


class DebuggerOptimizer:

    def optimize(self, fixes):
        if not isinstance(fixes, list):
            return []

        try:
            fixes = self._remove_invalid(fixes)
            fixes = self._deduplicate(fixes)
            fixes = self._prioritize(fixes)
            fixes = self._stabilize(fixes)
            fixes = self._limit(fixes)
            return fixes

        except Exception as e:
            log_error(f"[STAGE25] Debugger optimization failed → {e}")
            return fixes

    def _remove_invalid(self, fixes):
        result = []
        for f in fixes:
            if not isinstance(f, dict):
                continue

            code = f.get("fix")
            file_path = f.get("file")

            if not code or not isinstance(code, str):
                continue

            if not file_path:
                continue

            result.append(f)

        return result

    def _deduplicate(self, fixes):
        seen = set()
        unique = []

        for f in fixes:
            key = (
                f.get("file"),
                str(f.get("fix")).strip(),
                f.get("type")
            )

            if key not in seen:
                seen.add(key)
                unique.append(f)

        return unique

    def _prioritize(self, fixes):
        def score(f):
            confidence = f.get("confidence", 0)
            impact = self._safe_impact(f)
            risk = f.get("risk_score", f.get("risk", 0))

            return (
                (confidence * 0.6) +
                (impact * 0.3) -
                (risk * 0.2)
            )

        try:
            return sorted(fixes, key=score, reverse=True)
        except Exception:
            return fixes

    def _safe_impact(self, fix):
        try:
            impact = fix.get("impact", {})

            if isinstance(impact, dict):
                level = impact.get("impact")

                if level == "high":
                    return 100
                elif level == "medium":
                    return 60
                elif level == "low":
                    return 20

            return 0

        except Exception:
            return 0

    def _stabilize(self, fixes):
        stable = []

        for f in fixes:
            confidence = f.get("confidence", 0)
            risk = f.get("risk_score", f.get("risk", 0))

            if risk > 0.9:
                continue

            if risk > 0.6 and confidence < 75:
                continue

            stable.append(f)

        return stable

    def _limit(self, fixes, top_k=5):
        return fixes[:top_k]