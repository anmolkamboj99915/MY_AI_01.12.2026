import re
from core.functions.logging.logger import log_error


class RefactorEngine:
    """
    Stage 24: Safe Refactor Engine
    """

    def refactor(self, fixes):
        if not isinstance(fixes, list):
            return []

        try:
            improved = []

            for f in fixes:
                if not isinstance(f, dict):
                    continue

                new_fix = self._refactor_fix(f)

                if new_fix:
                    improved.append(new_fix)

            return improved

        except Exception as e:
            log_error(f"[STAGE24] Refactor failed → {e}")
            return fixes

    def _refactor_fix(self, fix):
        try:
            code = fix.get("fix")

            if not isinstance(code, str) or not code.strip():
                return fix

            code = self._cleanup_whitespace(code)
            code = self._simplify_patterns(code)
            code = self._safe_renames(code)

            # ✅ FIX 1: avoid mutating original
            new_fix = dict(fix)
            new_fix["fix"] = code
            new_fix["type"] = "refactored_fix"

            return new_fix

        except Exception:
            return fix

    def _cleanup_whitespace(self, code):
        try:
            lines = code.split("\n")
            cleaned = [line.rstrip() for line in lines if line.strip() != ""]
            return "\n".join(cleaned)
        except Exception:
            return code

    def _simplify_patterns(self, code):
        try:
            code = code.replace("pass\npass", "pass")

            # ✅ FIX 2: safe pattern
            code = re.sub(r"\breturn\s+None\b", "return", code)

            return code

        except Exception:
            return code

    def _safe_renames(self, code):
        try:
            replacements = {
                "tmp_var": "temp",
                "val1": "value",
            }

            # ✅ FIX 2: word-boundary safe replace
            for k, v in replacements.items():
                code = re.sub(rf"\b{k}\b", v, code)

            return code

        except Exception:
            return code