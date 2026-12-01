import os


class CrossFilePropagator:
    """
    Safely propagates certain fixes to related files.
    """

    MAX_TARGETS = 10

    def plan(self, project_path, target_file, related_files, structured_fixes):

        if not isinstance(structured_fixes, list):
            return []

        plans = []

        refactors = [
            f for f in structured_fixes
            if isinstance(f, dict) and f.get("type") == "refactor"
        ]

        if not refactors:
            return []

        count = 0

        for rel_path in related_files:
            if count >= self.MAX_TARGETS:
                break

            try:
                # 🔥 FIX 1 — resolve full path correctly
                full_path = self._resolve(project_path, rel_path)

                if not full_path or not os.path.isfile(full_path):
                    continue

                with open(full_path, "r", encoding="utf-8", errors="ignore") as f:
                    code = f.read(200000)

                # 🔥 FIX 2 — normalize target module name
                if not self._is_relevant(code, target_file):
                    continue

                plans.append({
                    "file": self._rel(project_path, full_path),
                    "fixes": refactors
                })

                count += 1

            except Exception:
                continue

        return plans

    # ---------------- helpers ----------------

    def _is_relevant(self, code, target_file):

        # 🔥 FIX 2 — normalize module name
        name = os.path.basename(target_file).replace(".py", "").lower()

        if not isinstance(code, str) or not name:
            return False

        for line in code.splitlines():
            line = line.strip().lower()

            if line.startswith("import ") or line.startswith("from "):
                if name in line:
                    return True

        return False

    def _resolve(self, project_path, rel_path):
        try:
            if os.path.isabs(rel_path):
                return rel_path
            return os.path.abspath(os.path.join(project_path, rel_path))
        except Exception:
            return None

    def _rel(self, project_path, full_path):
        try:
            # 🔥 FIX 3 — normalize path format (match DependencyGraph)
            return os.path.relpath(full_path, project_path).replace("\\", "/")
        except Exception:
            return full_path