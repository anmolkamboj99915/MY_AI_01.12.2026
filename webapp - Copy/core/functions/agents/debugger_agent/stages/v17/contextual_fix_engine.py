from core.functions.logging.logger import log_error


class ContextualFixEngine:
    """
    Stage-17: Context-Aware Fix Engine
    Enhances fixes using root cause + code context
    """

    def enhance(self, fixes, project_files=None):
        try:
            if not isinstance(fixes, list):
                return []

            enhanced = []

            for fix in fixes:
                if not isinstance(fix, dict):
                    continue

                new_fix = dict(fix)

                root = str(fix.get("root_cause") or "").lower()

                # Context-based enhancement
                if "missing dependency import" in root:
                    new_fix["priority"] = "high"
                    base_conf = self._to_int(new_fix.get("confidence"), 50)
                    new_fix["confidence"] = min(100, base_conf + 10)

                elif "syntax" in root:
                    new_fix["priority"] = "high"

                elif "type mismatch" in root:
                    new_fix["priority"] = "medium"

                else:
                    new_fix["priority"] = "low"

                enhanced.append(new_fix)

            return enhanced

        except Exception as e:
            log_error(f"[CONTEXT_FIX_ENGINE] Failed → {e}")
            return fixes if isinstance(fixes, list) else []

    def _to_int(self, value, default=0):
        try:
            return int(value)
        except Exception:
            return default