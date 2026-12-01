import ast
from core.functions.logging.logger import log_error


class DependencyChecker:
    """
    Stage-2: Cross-file Dependency Validation

    Detects:
    - Missing local module dependencies
    - Broken internal imports
    """

    def check(self, project_files, request_id=None):
        results = []

        if not isinstance(project_files, list):
            return results

        try:
            available_modules = set()

            # ---------------- BUILD MODULE MAP ----------------
            for item in project_files:
                if not isinstance(item, dict):
                    continue

                file_path = item.get("file")
                module_name = self._to_module_name(file_path)

                if module_name:
                    available_modules.add(module_name)

            seen = set()

            # ---------------- VALIDATE IMPORTS ----------------
            for item in project_files:
                if not isinstance(item, dict):
                    continue

                file_path = item.get("file")
                code = item.get("code")

                if not file_path or not isinstance(code, str):
                    continue

                try:
                    tree = ast.parse(code)
                except Exception:
                    continue  # syntax handled earlier

                for node in ast.walk(tree):

                    # -------- import x --------
                    if isinstance(node, ast.Import):
                        for alias in node.names:
                            name = alias.name.split(".")[0]

                            # ✅ FIX: only flag if likely local but missing
                            if name in available_modules:
                                continue  # exists → OK

                            # heuristic: ignore common stdlib / external patterns
                            if name.startswith("_") or len(name) < 2:
                                continue

                            key = (file_path, name)
                            if key not in seen:
                                seen.add(key)
                                results.append({
                                    "type": "dependency_warning",
                                    "file": file_path,
                                    "message": f"Unresolved module reference: {name}",
                                    "line": getattr(node, "lineno", None)
                                })

                    # -------- from x import y --------
                    elif isinstance(node, ast.ImportFrom):
                        module = node.module

                        if node.level and node.level > 0:
                            continue  # skip relative safely

                        if not module:
                            continue

                        base = module.split(".")[0]

                        # ✅ FIX: only flag if missing
                        if base in available_modules:
                            continue  # exists → OK

                        if base.startswith("_") or len(base) < 2:
                            continue

                        key = (file_path, base)
                        if key not in seen:
                            seen.add(key)
                            results.append({
                                "type": "dependency_warning",
                                "file": file_path,
                                "message": f"Unresolved module reference: {base}",
                                "line": getattr(node, "lineno", None)
                            })

        except Exception as e:
            log_error(f"[DEPENDENCY_CHECKER] Failed → {e}", request_id=request_id)

        return results

    # -------------------------
    # HELPERS
    # -------------------------

    def _to_module_name(self, file_path):
        try:
            if not isinstance(file_path, str):
                return ""
            if not file_path.endswith(".py"):
                return ""

            file_path = file_path.replace("\\", "/")
            name = file_path.split("/")[-1].replace(".py", "")
            return name.strip()

        except Exception:
            return ""