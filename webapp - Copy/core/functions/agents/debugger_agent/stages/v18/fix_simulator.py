from core.functions.logging.logger import log_error


class FixSimulator:
    """
    Stage-18: Multi-Fix Simulation Engine
    """

    def simulate(self, fixes):
        try:
            if not isinstance(fixes, list):
                return []

            scored = []

            for fix in fixes:
                if not isinstance(fix, dict):
                    continue

                score = self._score_fix(fix)

                new_fix = dict(fix)
                new_fix["simulation_score"] = score
                scored.append(new_fix)

            scored.sort(key=lambda x: x.get("simulation_score", 0), reverse=True)

            return scored

        except Exception as e:
            log_error(f"[FIX_SIMULATOR] Failed → {e}")
            return fixes if isinstance(fixes, list) else []

    def _score_fix(self, fix):
        try:
            score = self._to_int(fix.get("confidence"), 50)

            impact = fix.get("impact") or {}
            if impact.get("impact") == "high":
                score += 20
            elif impact.get("impact") == "medium":
                score += 10

            if fix.get("priority") == "high":
                score += 15

            return max(0, min(100, score))

        except Exception:
            return 0

    def simulate_combinations(self, fixes, max_combinations=5):
        try:
            if not isinstance(fixes, list):
                return fixes

            combos = []
            n = min(len(fixes), max_combinations)

            for i in range(n):
                for j in range(i + 1, n):
                    f1 = fixes[i]
                    f2 = fixes[j]

                    if not isinstance(f1, dict) or not isinstance(f2, dict):
                        continue

                    c1 = self._to_int(f1.get("confidence"), 50)
                    c2 = self._to_int(f2.get("confidence"), 50)

                    combined = {
                        "file": f1.get("file"),
                        "fix": f"{f1.get('fix','')}\n{f2.get('fix','')}",
                        "confidence": int((c1 + c2) / 2),
                        "combined": True
                    }

                    combos.append(combined)

            return fixes + combos

        except Exception as e:
            log_error(f"[FIX_SIMULATOR] Combo failed → {e}")
            return fixes

    def _to_int(self, value, default=0):
        try:
            return int(value)
        except Exception:
            return default