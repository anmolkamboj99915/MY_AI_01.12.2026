from core.logger import log_error


class StrategyEngine:
    """
    PURPOSE:
    - Decide HOW to execute fixes
    - Adapt behavior based on task types
    - Prevent risky operations

    OUTPUT:
    {
        "mode": "safe_mode" | "debug_mode" | "optimize_mode",
        "batch_size": int,
        "allow_aggressive": bool
    }

    GUARANTEE:
    - Deterministic output
    - Never raises exception
    """

    def choose(self, tasks: list) -> dict:
        if not tasks or not isinstance(tasks, list):
            return self._default()

        try:
            task_types = {
                task
                for t in tasks
                if isinstance(t, dict)
                for task in [str(t.get("task")).strip().lower()]
                if task
            }

            # ---------------------------
            # SAFE MODE (syntax errors)
            # ---------------------------
            # enforce priority order
            priority_order = [
                "fix_syntax",
                "fix_runtime",
                "fix_type",
                "fix_security",
                "fix_logic",
                "fix_lint"
            ]

            for p in priority_order:
                if p in task_types:

                    if p == "fix_syntax":
                        return {
                            "mode": "safe_mode",
                            "batch_size": 1,
                            "allow_aggressive": False
                        }

                    if p == "fix_runtime":
                        return {
                            "mode": "debug_mode",
                            "batch_size": 2,
                            "allow_aggressive": False
                        }

                    if p in ("fix_type", "fix_security"):
                        return {
                            "mode": "debug_mode",
                            "batch_size": 2,
                            "allow_aggressive": False
                        }

                    if p in ("fix_logic", "fix_lint"):
                        return {
                            "mode": "optimize_mode",
                            "batch_size": 3,
                            "allow_aggressive": True
                        }

            # ✅ REQUIRED FALLBACK
            return self._default()

        except Exception as e:
            log_error(f"[STRATEGY] Failed: {e}")
            return self._default()

    # -----------------------------------
    # DEFAULT FALLBACK
    # -----------------------------------
    def _default(self) -> dict:
        return {
            "mode": "safe_mode",
            "batch_size": 1,
            "allow_aggressive": False
        }