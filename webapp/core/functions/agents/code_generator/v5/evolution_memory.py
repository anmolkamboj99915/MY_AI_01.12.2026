from core.functions.logging.logger import log_info, log_error
import threading


class EvolutionMemory:
    """
    Stage-5 Evolution Memory

    Purpose:
    - Store long-term evolution insights
    - Track:
        - high-performing patterns
        - repeated failures
        - improvement signals

    Used by:
    - DecisionEngine
    - PromptEvolution
    - SelfModifier
    - Future Stage-6 autonomy
    """

    def __init__(self, max_items=200):
        self._lock = threading.Lock()
        self._max_items = max(int(max_items), 50)

        self._success_patterns = []
        self._failure_patterns = []
        self._history = []

    # ---------------------------
    # SAFETY HELPERS
    # ---------------------------

    def _safe_str(self, value):
        try:
            return str(value or "").strip()
        except Exception:
            return ""

    def _safe_dict(self, data):
        return data if isinstance(data, dict) else {}

    def _safe_list(self, data):
        if isinstance(data, (list, tuple, set)):
            return list(data)
        return []

    def _deduplicate(self, items, key_fn):
        seen = set()
        result = []
        for item in items:
            key = key_fn(item)
            if key and key not in seen:
                seen.add(key)
                result.append(item)
        return result

    # ---------------------------
    # RECORD ENTRY
    # ---------------------------

    def record(self, code=None, score=None, feedback=None, context=None):
        """
        Store generation result
        """
        try:
            entry = {
                "code": self._safe_str(code)[:1000],
                "score": float(score) if isinstance(score, (int, float)) else 0.0,
                "feedback": self._safe_dict(feedback),
                "context": self._safe_dict(context)
            }

            with self._lock:
                self._history.append(entry)
                self._history = self._history[-self._max_items:]

            self._classify(entry)

            log_info(f"[EVOLUTION_MEMORY] Recorded (score={entry['score']})")

        except Exception as e:
            log_error(f"[EVOLUTION_MEMORY] Record failed → {e}")

    # ---------------------------
    # CLASSIFICATION
    # ---------------------------

    def _classify(self, entry):
        try:
            score = entry.get("score", 0)

            if score >= 75:
                self._store_success(entry)
            elif score < 40:
                self._store_failure(entry)

        except Exception as e:
            log_error(f"[EVOLUTION_MEMORY] Classification failed → {e}")

    def _store_success(self, entry):
        with self._lock:
            self._success_patterns.append(entry)
            self._success_patterns = self._success_patterns[-50:]

    def _store_failure(self, entry):
        with self._lock:
            self._failure_patterns.append(entry)
            self._failure_patterns = self._failure_patterns[-50:]

    # ---------------------------
    # RETRIEVAL
    # ---------------------------

    def get_success_patterns(self, limit=5):
        try:
            with self._lock:
                data = self._safe_list(self._success_patterns)
                return data[-limit:]
        except Exception:
            return []

    def get_failure_patterns(self, limit=5):
        try:
            with self._lock:    
                data = self._safe_list(self._failure_patterns)
                return data[-limit:]
        except Exception:
            return []

    def get_recent(self, limit=10):
        try:
            with self._lock:
                data = self._safe_list(self._history)
                return data[-limit:]
        except Exception:
            return []

    # ---------------------------
    # BUILD CONTEXT BLOCKS
    # ---------------------------

    def build_success_block(self):
        try:
            patterns = self.get_success_patterns()

            lines = []
            for p in patterns:
                code = self._safe_str(p.get("code"))
                if code:
                    lines.append("- successful pattern detected")

            if not lines:
                return ""

            return f"""
SUCCESSFUL GENERATION PATTERNS:
{chr(10).join(lines[:5])}
""".strip()

        except Exception as e:
            log_error(f"[EVOLUTION_MEMORY] Success block failed → {e}")
            return ""

    def build_failure_block(self):
        try:
            patterns = self.get_failure_patterns()

            lines = []
            for p in patterns:
                feedback = self._safe_dict(p.get("feedback"))
                issues = self._safe_list(feedback.get("issues", []))

                for issue in issues[:2]:
                    text = self._safe_str(issue)
                    if text:
                        lines.append(f"- avoid: {text}")

            if not lines:
                return ""

            return f"""
KNOWN FAILURE PATTERNS:
{chr(10).join(lines[:5])}
""".strip()

        except Exception as e:
            log_error(f"[EVOLUTION_MEMORY] Failure block failed → {e}")
            return ""

    def build_context(self):
        """
        Combined memory block for prompt injection
        """
        try:
            blocks = []

            success = self.build_success_block()
            failure = self.build_failure_block()

            if success:
                blocks.append(success)
            if failure:
                blocks.append(failure)

            return "\n\n".join(blocks).strip()

        except Exception as e:
            log_error(f"[EVOLUTION_MEMORY] Context build failed → {e}")
            return ""

    # ---------------------------
    # ANALYTICS
    # ---------------------------

    def get_stats(self):
        try:
            with self._lock:
                return {
                    "total": len(self._history),
                    "success": len(self._success_patterns),
                    "failures": len(self._failure_patterns)
                }
        except Exception:
            return {}