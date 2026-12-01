class MultiStepPlanner:
    """
    Builds multi-step execution plans from fixes + goals.
    """

    def build(self, fixes, goals=None):

        if not isinstance(fixes, list):
            fixes = []

        # 🔒 keep only valid fix types
        fixes = [f for f in fixes if isinstance(f, (dict, str))]

        if not isinstance(goals, list):
            goals = []

        plan = []

        try:
            critical = []
            secondary = []
            refactor = []
            exploratory = []

            # 🔥 FIX 1 — use structured type first
            for f in fixes:
                if isinstance(f, dict):
                    fix_type = str(f.get("type") or "").lower()
                else:
                    fix_type = str(f).lower()

                if fix_type in ("syntax_fix", "import_fix"):
                    critical.append(f)

                elif fix_type == "refactor":
                    refactor.append(f)

                elif fix_type in ("replace_code", "add_code", "insert_code"):
                    secondary.append(f)

                else:
                    exploratory.append(f)

            # 🔥 FIX 2 — dedup per group (NOT global)
            def _dedup(seq):
                seen_local = set()
                result = []
                for x in seq:
                    key = str(x)
                    if key not in seen_local:
                        seen_local.add(key)
                        result.append(x)
                return result

            critical = _dedup(critical)
            secondary = _dedup(secondary)
            exploratory = _dedup(exploratory)
            refactor = _dedup(refactor)

            # 🔥 FIX 3 — minimal contract (stage optional)
            if critical:
                plan.append({"fixes": critical})

            if secondary:
                plan.append({"fixes": secondary})

            if exploratory:
                plan.append({"fixes": exploratory})

            if refactor:
                plan.append({"fixes": refactor})

            if goals:
                goals = [g for g in goals if isinstance(g, (dict, str))]
                if goals:
                    plan.append({"fixes": goals})

            clean_plan = [
                step for step in plan
                if isinstance(step, dict)
                and isinstance(step.get("fixes"), list)
                and step.get("fixes")
            ]

            if not clean_plan and fixes:
                return [{"fixes": fixes}]

            return clean_plan

        except Exception:
            return []

    def flatten(self, plan):

        if not isinstance(plan, list):
            return []

        result = []

        try:
            for step in plan:
                if not isinstance(step, dict):
                    continue
                fixes = step.get("fixes")
                if isinstance(fixes, list):
                    result.extend(fixes)
        except Exception:
            return result

        return result