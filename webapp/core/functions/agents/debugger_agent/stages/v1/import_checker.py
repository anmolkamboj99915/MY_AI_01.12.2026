import ast
import builtins
from core.functions.logging.logger import log_error


class ImportChecker:
    """
    Stage-1: Import Validation

    Detects:
    - Missing imports (heuristic)
    - Invalid import usage
    """

    def check(self, file_path, code, request_id=None):
        results = []

        if not isinstance(code, str) or not code.strip():
            return results

        try:
            tree = ast.parse(code)
        except Exception as e:
            log_error(f"[IMPORT_CHECKER] AST parse failed → {file_path} | {e}", request_id=request_id)
            return results

        try:
            imports = set()
            used_names = []
            defined_names = set()

            for node in ast.walk(tree):

                # --- IMPORTS ---
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        if alias.name:
                            base = alias.name.split(".")[0]
                            imports.add(base)
                            if alias.asname:
                                imports.add(alias.asname)

                elif isinstance(node, ast.ImportFrom):
                    if node.module:
                        imports.add(node.module.split(".")[0])  # 🔧 FIX 2

                    for alias in node.names:
                        if alias.name != "*":
                            imports.add(alias.asname or alias.name)

                # --- DEFINITIONS (avoid false positives) ---
                elif isinstance(node, (ast.FunctionDef, ast.ClassDef)):
                    defined_names.add(node.name)

                elif isinstance(node, ast.Assign):
                    for target in node.targets:
                        if isinstance(target, ast.Name):
                            defined_names.add(target.id)

                elif isinstance(node, ast.arg):
                    defined_names.add(node.arg)

                # 🔧 FIX 1: handle loop variables
                elif isinstance(node, ast.For):
                    if isinstance(node.target, ast.Name):
                        defined_names.add(node.target.id)

                # 🔧 FIX 1: handle with-as variables
                elif isinstance(node, ast.With):
                    for item in node.items:
                        if isinstance(item.optional_vars, ast.Name):
                            defined_names.add(item.optional_vars.id)

                # 🔧 FIX 1: handle comprehensions
                elif isinstance(node, ast.comprehension):
                    if isinstance(node.target, ast.Name):
                        defined_names.add(node.target.id)

                # --- USAGE ---
                elif isinstance(node, ast.Name):
                    if isinstance(node.ctx, ast.Load):
                        used_names.append((node.id, getattr(node, "lineno", None)))

            seen = set()

            for name, lineno in used_names:

                if name in imports:
                    continue

                if name in defined_names:
                    continue

                # Builtins safe check
                if hasattr(builtins, name):
                    continue

                if name.startswith("_"):
                    continue

                key = name.lower()
                if key in seen:
                    continue
                seen.add(key)

                # Heuristic: possible external dependency
                if len(name) > 2:
                    results.append({
                        "type": "import_warning",
                        "file": file_path,
                        "message": f"Possible missing import: {name}",
                        "line": lineno
                    })

        except Exception as e:
            log_error(f"[IMPORT_CHECKER] Failed → {file_path} | {e}", request_id=request_id)

        return results