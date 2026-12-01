import json


class GoalGenerator:
    """
    Generates additional improvement goals beyond fixing errors.
    """

    MAX_GOALS = 10

    def generate(self, file_path, code, error_context=""):
        if not isinstance(code, str):
            code = str(code or "")

        goals = []

        try:
            # 🔒 strict error_context validation
            if isinstance(error_context, str) and error_context.strip():
                goals.append({
                    "type": "fix_error",
                    "priority": 1,
                    "context": error_context.strip()[:500]
                })

            # 🔹 Detect large functions
            if self._has_large_function(code):
                goals.append({
                    "type": "refactor_large_function",
                    "priority": 2
                })

            # 🔹 Detect duplicate imports
            if self._has_duplicate_imports(code):
                goals.append({
                    "type": "cleanup_imports",
                    "priority": 3
                })

            # 🔹 Detect missing structure
            if "def " not in code and "class " not in code:
                goals.append({
                    "type": "improve_structure",
                    "priority": 4
                })

            # 🔹 Detect long file
            if len(code.splitlines()) > 300:
                goals.append({
                    "type": "split_file",
                    "priority": 5
                })

            # 🔹 detect missing error handling
            if not self._has_error_handling(code):
                goals.append({
                    "type": "add_error_handling",
                    "priority": 3
                })

            # 🔹 detect missing logging
            if "log_" not in code:
                goals.append({
                    "type": "add_logging",
                    "priority": 4
                })

            # 🔒 correct dedup (preserve context)
            seen = set()
            unique = []

            for g in goals:
                try:
                    key = json.dumps(g, sort_keys=True)
                except Exception:
                    key = str(g)

                if key not in seen:
                    seen.add(key)
                    unique.append(g)

            goals = unique

            # sort by priority
            goals.sort(key=lambda x: x.get("priority", 10))

            return goals[:self.MAX_GOALS]

        except Exception:
            return []

    def _has_large_function(self, code):
        try:
            lines = code.splitlines()
            current_indent = None
            count = 0

            for line in lines:
                stripped = line.lstrip()

                if stripped.startswith("def "):
                    current_indent = len(line) - len(stripped)
                    count = 0
                    continue

                if current_indent is not None:
                    indent = len(line) - len(stripped)

                    if stripped == "" or indent > current_indent:
                        count += 1
                    else:
                        current_indent = None
                        count = 0

                    if count > 80:
                        return True

        except Exception:
            return False

        return False

    def _has_duplicate_imports(self, code):
        seen = set()

        try:
            for line in code.splitlines():
                line = " ".join(line.strip().split())

                if line.startswith("import ") or line.startswith("from "):
                    if line in seen:
                        return True
                    seen.add(line)

        except Exception:
            return False

        return False

    def _has_error_handling(self, code):
        try:
            for line in code.splitlines():
                stripped = line.strip()
                if stripped.startswith("try:"):
                    return True
                if stripped.startswith("except"):
                    return True
        except Exception:
            return False

        return False