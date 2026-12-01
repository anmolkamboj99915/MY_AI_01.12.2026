from core.functions.logging.logger import log_info, log_error


class SelfEvolution:
    """
    Stage-20: Self-Evolving Debugger
    Learns from success/failure cycles
    """

    def __init__(self, memory=None):
        self.memory = memory

    def learn(self, errors, fixes, success=True):
        try:
            if not self.memory:
                return

            tag = "success" if success else "failure"

            safe_errors = errors if isinstance(errors, list) else []
            for err in safe_errors[:10]:
                msg = self._extract(err)
                if msg:
                    self.memory.store(msg, tag)

            safe_fixes = fixes if isinstance(fixes, list) else []
            for fix in safe_fixes[:10]:
                code = self._extract_fix(fix)
                if code:
                    self.memory.store(code, tag)

            log_info(f"[SELF_EVOLUTION] Learned from {tag}")

        except Exception as e:
            log_error(f"[SELF_EVOLUTION] Failed → {e}")

    def _extract(self, err):
        try:
            if isinstance(err, dict):
                return str(err.get("message") or "").strip()
            if isinstance(err, str):
                return err.strip()
        except Exception:
            return ""
        return ""

    def _extract_fix(self, fix):
        try:
            if isinstance(fix, dict):
                return str(fix.get("fix") or "").strip()
            if isinstance(fix, str):
                return fix.strip()
        except Exception:
            return ""
        return ""