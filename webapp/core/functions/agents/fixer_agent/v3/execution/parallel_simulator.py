class ParallelSimulator:
    """
    Simulates multiple fix strategies and selects the best result.
    """

    def simulate(
        self,
        base_code,
        fix_groups,
        patch_engine,
        safety_guard,
        diff_tracker
    ):
        if not isinstance(base_code, str):
            base_code = str(base_code or "")

        if not isinstance(fix_groups, list):
            return self._fallback(base_code)

        results = []

        for group in fix_groups:

            if not isinstance(group, list) or not group:
                continue

            candidate = self._apply_group(
                base_code,
                group,
                patch_engine,
                safety_guard
            )

            diff = {"change_size": abs(len(candidate) - len(base_code))}
            try:
                if diff_tracker and hasattr(diff_tracker, "track"):
                    diff = diff_tracker.track(base_code, candidate)
            except Exception:
                pass

            score = self._score(base_code, candidate, diff)

            results.append({
                "code": candidate,
                "score": score,
                "diff": diff,
                "fixes": group
            })

        if not results:
            return self._fallback(base_code)

        best = max(results, key=lambda x: x["score"])

        if best.get("score", 0) <= 0:
            return self._fallback(base_code)

        return {
            "code": best.get("code"),
            "score": best.get("score"),
            "diff": best.get("diff"),
            "fixes": best.get("fixes"),
            "changed": best.get("code") != base_code
        }

    def _apply_group(self, base_code, fixes, patch_engine, safety_guard):
        code = base_code

        if not isinstance(fixes, list):
            return code

        for fix in fixes:
            original_fix = fix  # 🔒 preserve for safety

            try:
                # safety check
                if safety_guard and hasattr(safety_guard, "is_safe"):
                    if not safety_guard.is_safe(original_fix):
                        continue

                if not patch_engine or not hasattr(patch_engine, "apply"):
                    continue

                candidate = patch_engine.apply(code, fix)

                # 🔒 critical safety check
                if (
                    isinstance(candidate, str)
                    and candidate.strip()
                    and candidate != code
                ):
                    code = candidate

            except Exception:
                continue

        return code

    def _score(self, before, after, diff):
        try:
            if before == after:
                return -10

            score = 10

            if isinstance(diff, dict):
                change_size = diff.get("change_size", 0)

                if change_size < 5:
                    score += 5
                elif change_size < 50:
                    score += 15
                elif change_size < 200:
                    score -= 10
                else:
                    score -= 25  # 🔥 stronger penalty

            try:
                compile(after, "<simulator>", "exec")
                score += 15
            except Exception:
                return -100

            return score

        except Exception:
            return 0

    def _fallback(self, base_code):
        return {
            "code": base_code,
            "score": 0,
            "diff": None,
            "fixes": [],
            "changed": False
        }