class StrategyEngine:
    """
    Lightweight fallback ranking layer.

    NOTE:
    - used only when ConfidenceEngine is unavailable
    - deterministic + safe
    """

    def rank(self, fixes, memory_stats=None):

        if not isinstance(fixes, list):
            return []

        def score(fix):
            try:
                # 🔥 FIX 1 — use structured type
                if isinstance(fix, dict):
                    fix_type = str(fix.get("type") or "").lower()
                    content = str(fix.get("content") or "").lower()
                else:
                    fix_type = ""
                    content = str(fix).lower()

                s = 0

                # ---------------- HIGH VALUE ----------------
                if fix_type in ("import_fix",):
                    s += 6

                if fix_type in ("replace_code", "add_code"):
                    s += 5

                if fix_type == "refactor" and "rename" in content:
                    s += 7

                # ---------------- MEDIUM ----------------
                if "syntax" in content:
                    s += 4

                if fix_type in ("add_code", "insert_code"):
                    s += 2

                # ---------------- LOW VALUE / RISK ----------------
                if fix_type == "delete_code":
                    s -= 3

                if fix_type == "refactor" and "rename" not in content:
                    s -= 2

                # 🔥 FIX 2 — safer memory influence (weak bias only)
                if isinstance(memory_stats, dict):
                    success = int(memory_stats.get("success", 0))
                    failed = int(memory_stats.get("failed", 0))

                    if success > failed:
                        s += 1
                    elif failed > success:
                        s -= 1

                return s

            except Exception:
                return 0

        try:
            # 🔥 FIX 3 — stable dedup (preserve order)
            seen = set()
            unique = []
            for f in fixes:
                key = str(f)
                if key not in seen:
                    seen.add(key)
                    unique.append(f)

            return sorted(unique, key=score, reverse=True)

        except Exception:
            return fixes if isinstance(fixes, list) else []