class PlanningGraph:
    """
    Builds dependency-aware execution graph across files.
    Prevents random cross-file fixing.
    """

    def build(self, target_file, related_files, structured_fixes):
        """
        :return: ordered execution plan
        """

        if not target_file:
            return []

        plan = []

        # Step 1 → primary file first
        plan.append({
            "file": target_file,
            "priority": 0,
            "fixes": structured_fixes
        })

        # Step 2 → dependent files (lower priority)
        priority = 1
        for f in related_files:
            if f == target_file:
                continue

            plan.append({
                "file": f,
                "priority": priority,
                "fixes": structured_fixes
            })
            priority += 1

        # sort by priority
        try:
            plan.sort(key=lambda x: x["priority"])
        except Exception:
            pass

        return plan