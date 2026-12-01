import ast
from core.functions.logging.logger import log_error


class SyntaxChecker:
    """
    Stage-1: Syntax Validation

    Detects:
    - Syntax errors
    - Indentation errors
    - Invalid Python structures (AST parse failure)
    """

    def check(self, file_path, code, request_id=None):
        results = []

        if not isinstance(code, str):
            log_error(f"[SYNTAX_CHECKER] Invalid code input → {file_path}", request_id=request_id)
            return results

        if not code.strip():
            return results  # structure validator handles this

        try:
            ast.parse(code)
            return results  # no syntax issues

        # 🔥 correct order (IndentationError first)
        except IndentationError as e:
            try:
                message = str(e.msg) if getattr(e, "msg", None) else str(e)

                snippet = None
                if getattr(e, "text", None):
                    snippet = str(e.text).strip()

                results.append({
                    "type": "indentation_error",
                    "file": file_path,
                    "message": message,
                    "line": getattr(e, "lineno", None),
                    "column": getattr(e, "offset", None),
                    "snippet": snippet
                })
            except Exception as inner:
                log_error(f"[SYNTAX_CHECKER] append failed → {file_path} | {inner}", request_id=request_id)
                results.append({
                    "type": "indentation_error",
                    "file": file_path,
                    "message": "Indentation error",
                    "line": None,
                    "column": None
                })

        except SyntaxError as e:
            try:
                message = str(e.msg) if getattr(e, "msg", None) else str(e)

                snippet = None
                if getattr(e, "text", None):
                    snippet = str(e.text).strip()

                results.append({
                    "type": "syntax_error",
                    "file": file_path,
                    "message": message,
                    "line": getattr(e, "lineno", None),
                    "column": getattr(e, "offset", None),
                    "snippet": snippet
                })
            except Exception as inner:
                log_error(f"[SYNTAX_CHECKER] append failed → {file_path} | {inner}", request_id=request_id)
                results.append({
                    "type": "syntax_error",
                    "file": file_path,
                    "message": "Syntax error",
                    "line": None,
                    "column": None
                })

        except Exception as e:
            log_error(f"[SYNTAX_CHECKER] Unexpected failure → {file_path} | {e}", request_id=request_id)
            results.append({
                "type": "syntax_error",
                "file": file_path,
                "message": f"Unexpected parsing failure: {str(e)}",
                "line": None,
                "column": None
            })

        return results