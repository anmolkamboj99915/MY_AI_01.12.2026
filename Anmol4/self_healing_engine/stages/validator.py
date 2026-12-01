import ast

from core.logger import log_error


class Validator:
    """
    PURPOSE:
    - Ensure code is structurally valid
    - Catch incomplete / broken logic
    - Prevent false "stable" exits
    """

    def run(self, code: str) -> dict:
        if not code or not code.strip():
            return {
                "status": "invalid",
                "reason": "Empty code"
            }

        # ------------------ AST PARSE CHECK ------------------ #
        try:
            tree = ast.parse(code)
        except SyntaxError as e:
            return {
                "status": "invalid",
                "reason": f"Syntax error: {e}"
            }
        except Exception as e:
            log_error(f"[VALIDATOR] AST parse failed: {e}")
            return {
                "status": "invalid",
                "reason": str(e)
            }

        # ------------------ BASIC CONTENT CHECK ------------------ #
        lines = [line.strip() for line in code.splitlines() if line.strip()]

        if not lines:
            return {
                "status": "invalid",
                "reason": "No executable content"
            }

        # ------------------ PLACEHOLDER DETECTION (SAFE) ------------------ #
        suspicious_tokens = {"todo", "fixme", "placeholder"}

        lowered = code.lower()

        # only flag if placeholder appears in executable lines (not comments)
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant) and isinstance(node.value, str):
                # skip pure string literals (docstrings / messages)
                continue

            text = ""
            try:
                if hasattr(ast, "unparse"):
                    text = ast.unparse(node).lower()
                else:
                    text = str(node).lower()
            except Exception:
                continue

            if any(token in text for token in suspicious_tokens):
                return {
                    "status": "invalid",
                    "reason": "Contains placeholder markers in executable code"
                }

        # ------------------ EXECUTION VALIDITY ------------------ #
        has_executable = any(
            isinstance(node, (
                ast.Assign,
                ast.Call,
                ast.FunctionDef,
                ast.AsyncFunctionDef,
                ast.ClassDef,
                ast.Return,
                ast.If,
                ast.For,
                ast.While
            ))
            for node in ast.walk(tree)
        )

        if not has_executable:
            return {
                "status": "invalid",
                "reason": "No meaningful executable logic"
            }

        # ------------------ PASS-ONLY CHECK ------------------ #
        meaningful_nodes = [
            node for node in ast.walk(tree)
            if isinstance(node, ast.stmt) and not isinstance(node, ast.Pass)
        ]

        if not meaningful_nodes:
            return {
                "status": "invalid",
                "reason": "Only contains 'pass' statements"
            }

        return {
            "status": "valid"
        }