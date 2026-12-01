import os

class RefactorPlanner:
    """
    Plans safe multi-file refactor actions.
    """

    MAX_TARGETS = 20

    def plan(self, target_file, dependency_graph, structured_fixes):

        if not target_file or not isinstance(dependency_graph, dict):
            return []

        if not isinstance(structured_fixes, list):
            return []

        # 🔥 FIX 1 — normalize consistently
        target_file = self._norm(target_file)

        try:
            refactors = [
                f for f in structured_fixes
                if isinstance(f, dict) and f.get("type") == "refactor"
            ][:10]

            if not refactors:
                return []

            dependents = self._find_dependents(dependency_graph, target_file)

            plan = []

            # always include target first
            plan.append({
                "file": target_file,
                "fixes": [dict(rf) for rf in refactors]
            })

            count = 0
            seen = {target_file}  # 🔥 FIX 2 — prevent duplicates

            for f in dependents:
                if count >= self.MAX_TARGETS:
                    break

                f_norm = self._norm(f)

                if f_norm in seen:
                    continue

                seen.add(f_norm)

                plan.append({
                    "file": f_norm,
                    "fixes": [dict(fx) for fx in refactors]
                })

                count += 1

            # sanitize
            clean = []
            for step in plan:
                if (
                    isinstance(step, dict)
                    and isinstance(step.get("file"), str)
                    and isinstance(step.get("fixes"), list)
                    and step.get("fixes")
                ):
                    clean.append(step)

            return clean

        except Exception:
            return []

    def _find_dependents(self, graph, target_file):

        results = []

        target_name = self._module_name(target_file)

        for file, deps in graph.items():

            file_norm = self._norm(file)

            for dep in deps:
                # 🔥 FIX 3 — relaxed + safe matching
                if (
                    dep == target_name
                    or target_name in dep
                ):
                    results.append(file_norm)
                    break

        # deduplicate preserve order
        seen = set()
        unique = []
        for r in results:
            if r not in seen:
                seen.add(r)
                unique.append(r)

        return unique

    def _module_name(self, file_path):
        try:
            name = os.path.basename(file_path)
            if name.endswith(".py"):
                name = name[:-3]
            return name
        except Exception:
            return ""

    def _norm(self, path):
        try:
            return str(path).replace("\\", "/").strip()
        except Exception:
            return str(path)