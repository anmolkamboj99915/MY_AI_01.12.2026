from core.functions.logging.logger import log_error


class RootCauseEngine:
    """
    Stage-6: Root Cause Analyzer

    Converts:
    raw_error + normalized_error → root cause insight
    """

    def analyze(self, errors, normalized_errors):
        results = []

        if not isinstance(errors, list):
            return results

        norm_map = self._build_norm_map(normalized_errors)

        for err in errors:
            try:
                if not isinstance(err, dict):
                    continue

                message = str(err.get("message") or "").lower()
                file_path = err.get("file")
                line = err.get("line")

                norm = self._match_normalized(message, norm_map)
                root = self._infer_root_cause(message, norm)

                if not root:
                    continue

                results.append({
                    "root_cause": root,
                    "file": file_path,
                    "line": line,
                    "confidence": self._confidence(root)
                })

            except Exception as e:
                log_error(f"[ROOT_CAUSE] Failed → {e}")

        return results

    def _build_norm_map(self, normalized_errors):
        mapping = {}

        if not isinstance(normalized_errors, list):
            return mapping

        for item in normalized_errors:
            if not isinstance(item, dict):
                continue

            key = self._norm_key(item)
            mapping[key] = item

        return mapping

    def _key(self, err):
        return (
            str(err.get("type")),
            str(err.get("message")).lower().strip()
        )

    def _norm_key(self, norm):
        return (
            str(norm.get("type")),
            str(norm.get("entity"))
        )

    def _infer_root_cause(self, message, norm):
        try:
            if not isinstance(norm, dict):
                norm = {}

            ntype = norm.get("type")

            # ---- Missing Import ----
            if ntype == "missing_import":
                entity = norm.get("entity")
                return f"Missing dependency import: {entity}"

            # ---- NoneType ----
            if ntype == "none_type_error":
                return "Variable initialized as None and used improperly"

            # ---- Attribute Error ----
            if ntype == "attribute_error":
                return "Invalid attribute access on object"

            # ---- Type Error ----
            if ntype == "type_error":
                return "Type mismatch or invalid operation between types"

            # ---- Syntax ----
            if ntype == "syntax_error":
                return "Invalid Python syntax structure"

            # ---- Fallback heuristics ----
            if "not iterable" in message:
                return "Attempted iteration over non-iterable object"

            if "has no attribute" in message:
                return "Object does not support requested attribute"

            if "unsupported operand" in message:
                return "Invalid operation between incompatible types"

            return None

        except Exception:
            return None

    def _confidence(self, root):
        try:
            if not root:
                return 0

            if "missing" in root.lower():
                return 90

            if "none" in root.lower():
                return 85

            if "invalid" in root.lower():
                return 75

            return 60

        except Exception:
            return 50
        
    def _match_normalized(self, message, norm_map):
        try:
            msg = str(message).lower()

            for (_, _), norm in norm_map.items():
                if not isinstance(norm, dict):
                    continue

                entity = str(norm.get("entity") or "").lower()

                # ✅ FIX 1: handle None entity → fallback to type match
                if not entity:
                    if norm.get("type") and norm.get("type") in msg:
                        return norm
                    continue

                if entity in msg:
                    return norm

            return {}

        except Exception:
            return {}