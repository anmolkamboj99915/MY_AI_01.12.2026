class GoalPlanner:
    """
    Converts fixes into execution plan compatible with Fixer v3 pipeline.
    """

    def build(self, fixes):
        """
        :param fixes: list of structured fix dicts
        :return: list of plan steps [{fixes: [...]}, ...]
        """

        if not isinstance(fixes, list):
            return []

        plan = []

        critical = []
        secondary = []
        refactors = []

        for f in fixes:
            if not isinstance(f, dict):
                continue

            fix_type = str(f.get("type") or "").lower()

            # 🔥 FIX 1 — use structured type (NOT string parsing)
            if fix_type in ("syntax_fix", "import_fix"):
                critical.append(f)

            elif fix_type == "refactor":
                refactors.append(f)

            else:
                secondary.append(f)

        # 🔥 FIX 2 — ensure valid structure
        if critical:
            plan.append({"fixes": list(critical)})

        if secondary:
            plan.append({"fixes": list(secondary)})

        if refactors:
            plan.append({"fixes": list(refactors)})

        return plan