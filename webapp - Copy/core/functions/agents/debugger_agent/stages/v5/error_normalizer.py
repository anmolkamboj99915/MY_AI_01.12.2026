import re
from core.functions.logging.logger import log_error


class ErrorNormalizer:
    """
    Stage-5: Error Normalization Engine

    Converts inconsistent error messages → structured format
    """

    def normalize(self, error):
        try:
            if not isinstance(error, dict):
                return None

            raw_message = error.get("message")
            if raw_message is None:
                return None

            message = str(raw_message).strip()
            if not message:
                return None

            msg_lower = message.lower()

            # ---- Missing Import ----
            match = re.search(r"(no module named|modulenotfounderror:)\s*['\"]?([a-zA-Z0-9_\.]+)['\"]?", msg_lower)
            if match:
                return {
                    "type": "missing_import",
                    "entity": match.group(2)
                }

            # ---- NoneType errors ----
            if "nonetype" in msg_lower:
                return {
                    "type": "none_type_error",
                    "entity": None
                }

            # ---- Attribute Error ----
            if "has no attribute" in msg_lower:
                attr_match = re.search(r"attribute\s+['\"]?([a-zA-Z0-9_]+)['\"]?", msg_lower)
                return {
                    "type": "attribute_error",
                    "entity": attr_match.group(1) if attr_match else None
                }

            # ---- Type Error ----
            if "typeerror" in msg_lower:
                return {
                    "type": "type_error",
                    "entity": None
                }

            # ---- Syntax Error ----
            if "syntaxerror" in msg_lower:
                return {
                    "type": "syntax_error",
                    "entity": None
                }

            # ---- Default fallback ----
            return {
                "type": "unknown_error",
                "entity": None
            }

        except Exception as e:
            log_error(f"[ERROR_NORMALIZER] Failed → {e}")
            return None

    def normalize_batch(self, errors):
        results = []

        if not isinstance(errors, list):
            return results

        for err in errors:
            normalized = self.normalize(err)
            if normalized:
                results.append(normalized)

        return results