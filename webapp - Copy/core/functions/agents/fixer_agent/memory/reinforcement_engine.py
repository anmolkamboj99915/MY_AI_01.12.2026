import json
import threading


class ReinforcementEngine:
    """
    Reinforcement learning layer (lightweight).

    Purpose:
    - reward good fixes
    - penalize bad fixes
    - guide future ranking decisions

    NOTE:
    - score-based, not ML
    """

    MAX_ENTRIES = 5000

    def __init__(self):
        self._lock = threading.Lock()
        self._scores = {}
        self._order = []

    def reward(self, key, value=1):
        """
        Increase score for a key (fix/strategy)
        """
        self._update(key, value)

    def penalize(self, key, value=1):
        """
        Decrease score for a key
        """
        self._update(key, -value)

    def get_score(self, key):
        try:
            key = self._normalize_key(key)

            with self._lock:
                return self._scores.get(key, 0)
        except Exception:
            return 0

    def _normalize_key(self, key):
        try:
            if isinstance(key, dict):
                fix = str(key.get("fix", "")).strip().lower()
                error = str(key.get("error", "")).lower().split(":")[0].strip()
                strategy = key.get("strategy")

                if isinstance(strategy, list):
                    strategy = tuple(sorted(str(s).lower() for s in strategy))
                else:
                    strategy = str(strategy or "").lower()

                return json.dumps({
                    "fix": fix[:500],
                    "error": error[:200],
                    "strategy": strategy
                }, sort_keys=True)

            return str(key).strip().lower()

        except Exception:
            return str(key)

    def _update(self, key, delta):
        if not key or key == {}:
            return

        key = self._normalize_key(key)

        with self._lock:
            if key not in self._scores:
                self._scores[key] = 0

            self._scores[key] = float(max(-50, min(50, self._scores[key] + delta)))
            self._order.append(key)

            # trim memory
            if len(self._order) > self.MAX_ENTRIES:
                old = self._order.pop(0)
                if old in self._scores:
                    self._scores[old] *= 0.95
                    if abs(self._scores[old]) < 0.01:
                        self._scores.pop(old, None)

    def rank(self, items):
        """
        Rank items based on reinforcement score
        """
        if not isinstance(items, list):
            return []

        try:
            return sorted(
                items,
                key=lambda x: self.get_score(x),
                reverse=True
            )
        except Exception:
            return items