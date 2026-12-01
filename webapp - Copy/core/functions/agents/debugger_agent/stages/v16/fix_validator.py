import ast
from core.functions.logging.logger import log_error


class FixValidator:
    """
    Stage-16: Fix Validation Engine
    """

    def validate(self, original_code, new_code):
        result = {
            "syntax_ok": True,
            "imports_ok": True,
            "logic_preserved": True,
            "risk": "low"
        }

        try:
            # --- Syntax Check ---
            try:
                ast.parse(new_code)
            except Exception:
                result["syntax_ok"] = False
                result["risk"] = "high"

            # --- Destructive Change Detection ---
            if isinstance(original_code, str) and isinstance(new_code, str):
                if len(new_code) < len(original_code) * 0.3:
                    result["logic_preserved"] = False
                    result["risk"] = "high"

            # --- Import Safety ---
            if isinstance(new_code, str) and "import *" in new_code:
                result["imports_ok"] = False
                result["risk"] = "medium"

        except Exception as e:
            log_error(f"[FIX_VALIDATOR] Failed → {e}")
            result["risk"] = "high"

        return result

    def is_valid(self, validation_result):
        try:
            if not isinstance(validation_result, dict):
                return False

            return (
                validation_result.get("syntax_ok")
                and validation_result.get("logic_preserved")
                and validation_result.get("imports_ok")
                and validation_result.get("risk") != "high"
            )
        except Exception:
            return False