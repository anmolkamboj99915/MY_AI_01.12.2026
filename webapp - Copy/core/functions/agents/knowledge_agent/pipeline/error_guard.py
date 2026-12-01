from core.functions.logging.logger import log_error


class ErrorGuard:
    """
    Stage 30 — Global Error Guard

    Purpose:
    - centralize error handling
    - classify failures
    - prevent corrupted outputs
    - ensure safe pipeline behavior

    Rules:
    - NO retries
    - NO loops
    - NO heavy logic
    """

    CRITICAL_STAGES = {
        "retrieval",
        "ranking",
        "context_engine",
        "output_validation",
    }
    
    _sentinel = object()
    
    def handle(self, stage_name, error, default=_sentinel):
        
        try:
            stage_name = str(stage_name or "").strip().lower()
        except Exception:
            stage_name = ""

        try:
            safe_error = str(error)
            log_error(f"[ERROR_GUARD] {stage_name} failed → {safe_error}")
        except Exception:
            pass

        # ---------------------------
        # CRITICAL STAGE → STOP OUTPUT
        # ---------------------------
        if stage_name in self.CRITICAL_STAGES:
            if default is not self._sentinel:
                return default

            # return safe type per stage
            if stage_name in ("retrieval", "ranking"):
                return []
            elif stage_name in ("context_engine", "output_validation"):
                return ""
            else:
                return None

        # ---------------------------
        # NON-CRITICAL → CONTINUE
        # ---------------------------
        if default is not self._sentinel:
            return default

        # safe generic fallback
        return None

    def is_critical(self, stage_name):
        try:
            stage_name = str(stage_name or "").strip().lower()
        except Exception:
            return False

        return stage_name in self.CRITICAL_STAGES