from .ast_patch_engine import ASTPatchEngine
from .patch_engine import PatchEngine

class HybridPatchEngine:
    """
    Combines:
    - AST-based patching (safe, structured)
    - String-based patching (fallback)

    Strategy:
    1. Try AST
    2. If no change → fallback to string patch
    """

    def __init__(self):
        self.ast_engine = ASTPatchEngine()
        self.string_engine = PatchEngine()

    def apply(self, code, fix):
        if not isinstance(code, str):
            code = str(code or "")

        if isinstance(fix, str):
            fix = {"type": "replace_code", "content": fix}

        if not isinstance(fix, dict):
            return code

        original_code = code

        # ---------------- TRY AST ----------------
        try:
            if hasattr(self.ast_engine, "apply") and callable(getattr(self.ast_engine, "apply", None)):
                ast_result = self.ast_engine.apply(code, fix)
            else:
                ast_result = code

            if (
                isinstance(ast_result, str)
                and ast_result.strip()
                and ast_result != original_code
            ):
                # 🔒 allow AST unless it's catastrophically broken
                if len(ast_result) >= len(original_code) * 0.3:
                    return ast_result

        except Exception:
            pass

        # ---------------- FALLBACK ----------------
        try:
            if hasattr(self.string_engine, "apply") and callable(getattr(self.string_engine, "apply", None)):
                result = self.string_engine.apply(code, fix)

                if (
                    isinstance(result, str)
                    and result.strip()
                    and result != original_code
                ):
                    return result

        except Exception:
            pass

        # 🔒 final safe return
        return original_code