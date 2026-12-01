import ast
from core.functions.logging.logger import log_error


class SemanticChecker:
    """
    Stage-2: Semantic / Logic Validation
    """

    def check(self, file_path, code, request_id=None):
        results = []

        if not isinstance(code, str) or not code.strip():
            return results

        try:
            tree = ast.parse(code)
        except Exception:
            return results

        # ✅ FIX 1: attach parent references
        for parent in ast.walk(tree):
            for child in ast.iter_child_nodes(parent):
                child.parent = parent

        try:
            defined_functions = {}
            called_functions = set()

            assigned_vars = {}
            used_vars = set()

            for node in ast.walk(tree):

                # -------- FUNCTION DEF --------
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):

                    # ✅ FIX 1: skip class methods properly
                    if isinstance(getattr(node, "parent", None), ast.ClassDef):
                        continue

                    defined_functions[node.name] = getattr(node, "lineno", None)

                    # ✅ FIX 2: track function arguments
                    for arg in node.args.args:
                        assigned_vars[arg.arg] = getattr(node, "lineno", None)

                    # async without await
                    if isinstance(node, ast.AsyncFunctionDef):
                        if not self._has_await(node) and len(node.body) > 1:
                            results.append({
                                "type": "semantic_warning",
                                "file": file_path,
                                "message": f"Async function '{node.name}' has no await",
                                "line": getattr(node, "lineno", None)
                            })

                # -------- FUNCTION CALL --------
                if isinstance(node, ast.Call):
                    if isinstance(node.func, ast.Name):
                        called_functions.add(node.func.id)

                # -------- VARIABLE ASSIGN --------
                if isinstance(node, (ast.Assign, ast.AnnAssign, ast.AugAssign)):
                    targets = []

                    if isinstance(node, ast.Assign):
                        targets = node.targets
                    elif isinstance(node, ast.AnnAssign):
                        targets = [node.target]
                    elif isinstance(node, ast.AugAssign):
                        targets = [node.target]

                    for target in targets:
                        if isinstance(target, ast.Name):
                            assigned_vars[target.id] = getattr(node, "lineno", None)

                # -------- VARIABLE USAGE --------
                if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load):
                    used_vars.add(node.id)

            seen = set()

            # -------- UNUSED FUNCTIONS --------
            for func_name, line in defined_functions.items():

                if func_name.startswith("_"):
                    continue

                if func_name in ("main", "run", "execute"):
                    continue

                if func_name not in called_functions:
                    key = ("func", func_name)
                    if key not in seen:
                        seen.add(key)
                        results.append({
                            "type": "semantic_warning",
                            "file": file_path,
                            "message": f"Function '{func_name}' defined but not used locally",
                            "line": line
                        })

            # -------- UNUSED VARIABLES --------
            for var_name, line in assigned_vars.items():

                if var_name.startswith("_"):
                    continue

                if var_name not in used_vars:
                    key = ("var", var_name)
                    if key not in seen:
                        seen.add(key)
                        results.append({
                            "type": "semantic_warning",
                            "file": file_path,
                            "message": f"Variable '{var_name}' assigned but never used",
                            "line": line
                        })

        except Exception as e:
            log_error(f"[SEMANTIC_CHECKER] Failed → {file_path} | {e}", request_id=request_id)

        return results

    # -------------------------
    # HELPERS
    # -------------------------

    def _has_await(self, node):
        try:
            for sub in ast.walk(node):
                if isinstance(sub, ast.Await):
                    return True
            return False
        except Exception:
            return False