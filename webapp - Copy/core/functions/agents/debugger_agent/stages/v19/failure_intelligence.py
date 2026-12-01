from core.functions.logging.logger import log_error


class FailureIntelligence:
    """
    Stage-19: Failure Intelligence Engine
    Learns from failures and boosts/rejects fixes
    """

    def analyze(self, fixes, memory=None):
        try:
            if not isinstance(fixes, list):
                return []

            enhanced = []

            common_errors = []
            if memory:
                try:
                    common = memory.get_common(limit=20)
                    common_errors = [str(x.get("error")).lower() for x in common]
                except Exception:
                    pass

            for fix in fixes:
                if not isinstance(fix, dict):
                    continue

                new_fix = dict(fix)

                fix_text = str(fix.get("fix") or "").lower()

                # Boost known good patterns
                if any(err in fix_text for err in common_errors):
                    base_conf = self._to_int(new_fix.get("confidence"), 50)
                    new_fix["confidence"] = min(100, base_conf + 10)

                # Penalize weak fixes
                if "review code" in fix_text or "check manually" in fix_text:
                    base_conf = self._to_int(new_fix.get("confidence"), 50)
                    new_fix["confidence"] = max(0, base_conf - 20)

                enhanced.append(new_fix)

            return enhanced

        except Exception as e:
            log_error(f"[FAILURE_INTELLIGENCE] Failed → {e}")
            return fixes if isinstance(fixes, list) else []

    def _to_int(self, value, default=0):
        try:
            return int(value)
        except Exception:
            return default