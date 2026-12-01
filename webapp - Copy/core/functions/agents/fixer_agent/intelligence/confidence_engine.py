class ConfidenceEngine:
    """
    Scores and ranks fixes BEFORE execution.
    """

    def score(self, fix, error_context, memory_adapter=None):
        try:
            try:
                import json
                content = json.dumps(fix, sort_keys=True).lower()
            except Exception:
                content = str(fix).lower()

            score = 0

            try:
                import json
                fix_key = json.dumps(fix, sort_keys=True)
            except Exception:
                fix_key = str(fix)

            # 🔹 normalize error (alignment fix)
            error_context = str(error_context or "").lower().strip()

            # 🔹 Heuristic signals
            if any(x in content for x in ["import ", "from ", "require("]):
                score += 20

            if "=>" in content:
                score += 15

            if "rename" in content:
                score += 20

            if "syntax" in content:
                score += 15

            if "delete" in content or "remove" in content:
                score -= 25

            # 🔹 Memory-based signals (FIXED ACCESS)
            failed = set()
            success = set()

            try:
                if memory_adapter and hasattr(memory_adapter, "memory"):
                    failed = set(
                        str(f) for f in memory_adapter.memory.get_failed_fixes(error_context)
                    )
                    success = set(
                        str(f) for f in memory_adapter.memory.get_successful_fixes(error_context)
                    )
            except Exception:
                pass

            if fix_key in failed:
                score -= 30

            if fix_key in success and fix_key not in failed:
                score += 25

            return float(max(-50, min(100, score)))

        except Exception:
            return 0

    def rank(self, fixes, memory_adapter, error_context):
        if not isinstance(fixes, list):
            return []

        try:
            scored = []
            for f in fixes:
                s = self.score(f, error_context, memory_adapter)
                scored.append((s, f))

            scored.sort(key=lambda x: x[0], reverse=True)

            # 🔥 cap for pipeline safety
            return [f for _, f in scored][:50]

        except Exception:
            return fixes