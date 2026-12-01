import threading


class LongHorizonMemory:
    """
    Stores high-level patterns across sessions.

    Focus:
    - repeated errors
    - successful strategies

    NOTE:
    - complements StrategyLearningEngine
    - lightweight (no ML, no embeddings)
    """

    MAX_ITEMS = 2000

    def __init__(self):
        self._lock = threading.Lock()
        self._patterns = []

    # ---------------- INTERNAL ----------------

    def _normalize_error(self, error):
        try:
            return str(error).lower().strip()
        except Exception:
            return ""

    def _base_error(self, error):
        try:
            return error.split(":")[0].strip()
        except Exception:
            return error

    # ---------------- RECORD ----------------

    def record(self, error, strategy, success):
        if not error or not strategy:
            return

        try:
            error_norm = self._normalize_error(error)
            strategy_str = str(strategy).strip().lower()

            key = (self._base_error(error_norm), strategy_str)

            entry = {
                "error": error_norm[:300],
                "strategy": strategy_str[:500],
                "success": bool(success),
                "key": key
            }

            with self._lock:
                # 🔒 deduplicate
                for p in self._patterns:
                    if p.get("key") == key:
                        return

                self._patterns.append(entry)

                if len(self._patterns) > self.MAX_ITEMS:
                    self._patterns = self._patterns[-self.MAX_ITEMS:]

        except Exception:
            pass

    # ---------------- SUGGEST ----------------

    def suggest(self, error):
        if not isinstance(error, str):
            return []

        error_norm = self._normalize_error(error)
        base = self._base_error(error_norm)

        scores = {}

        try:
            with self._lock:
                for p in self._patterns:
                    p_error = p.get("error", "")
                    p_base = self._base_error(p_error)

                    if base == p_base or base in p_base or p_base in base:
                        if p.get("success"):
                            strategy = p.get("strategy")
                            scores[strategy] = scores.get(strategy, 0) + 1

        except Exception:
            return []

        # 🔒 rank strategies by frequency
        ranked = sorted(scores.items(), key=lambda x: x[1], reverse=True)

        return [s for s, _ in ranked[:10]]