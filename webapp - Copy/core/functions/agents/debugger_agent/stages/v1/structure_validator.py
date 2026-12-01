import ast
from core.functions.logging.logger import log_error


class StructureValidator:
    """
    Stage-1: Basic Structure Validation

    Detects:
    - Empty files
    - Files with no executable structure
    - Suspicious minimal / broken code blocks
    """

    def check(self, file_path, code, request_id=None):
        results = []

        # --- Empty / whitespace file ---
        if not isinstance(code, str) or not code.strip():
            results.append({
                "type": "structure_error",
                "file": file_path,
                "message": "Empty or blank file",
                "line": None
            })
            return results

        try:
            tree = ast.parse(code)
        except Exception as e:
            log_error(f"[STRUCTURE_VALIDATOR] AST parse failed → {file_path} | {e}", request_id=request_id)
            return results

        try:
            body = getattr(tree, "body", [])

            if not body:
                results.append({
                    "type": "structure_warning",
                    "file": file_path,
                    "message": "No executable code found",
                    "line": None
                })

            meaningful_nodes = (
                ast.FunctionDef,
                ast.AsyncFunctionDef,
                ast.ClassDef,
                ast.Assign,
                ast.AnnAssign,
                ast.Import,
                ast.ImportFrom,
                ast.Expr,
                ast.If,
                ast.For,
                ast.While,
                ast.Try,
            )

            meaningful_count = 0
            only_pass = True
            only_imports = True
            has_docstring = False

            for node in body:

                # 🔧 FIX 1: robust docstring detection
                if isinstance(node, ast.Expr):
                    val = getattr(node, "value", None)
                    if isinstance(val, ast.Str) or (
                        isinstance(val, ast.Constant) and isinstance(val.value, str)
                    ):
                        has_docstring = True
                        continue

                if isinstance(node, meaningful_nodes):
                    meaningful_count += 1

                if not isinstance(node, ast.Pass):
                    only_pass = False

                if not isinstance(node, (ast.Import, ast.ImportFrom)):
                    only_imports = False

            # 🔧 FIX 2: skip false warning for docstring-only file
            if meaningful_count == 0 and not has_docstring:
                results.append({
                    "type": "structure_warning",
                    "file": file_path,
                    "message": "File has no meaningful code structure",
                    "line": None
                })

            if only_pass and body:
                results.append({
                    "type": "structure_warning",
                    "file": file_path,
                    "message": "File contains only placeholder 'pass' statements",
                    "line": getattr(body[0], "lineno", None)
                })

            if only_imports and body:
                results.append({
                    "type": "structure_warning",
                    "file": file_path,
                    "message": "File contains only imports (no logic implemented)",
                    "line": getattr(body[0], "lineno", None)
                })

        except Exception as e:
            log_error(f"[STRUCTURE_VALIDATOR] Failed → {file_path} | {e}", request_id=request_id)

        return results