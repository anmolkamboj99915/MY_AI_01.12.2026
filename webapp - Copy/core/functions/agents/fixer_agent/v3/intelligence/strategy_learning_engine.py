import threading


class StrategyLearningEngine:
    """
    Learns which strategies work best for different error types.
    """

    MAX_HISTORY = 3000

    def __init__(self):
        self._lock = threading.Lock()
        self._data = {}
        self._order = []

    # 🔒 single normalization source
    def _normalize(self, value):
        return str(value).lower().strip()

    def record(self, error_type, strategy, success):
        if not error_type or not strategy:
            return
        
        error_type = self._normalize(error_type)
        strategy = self._normalize(strategy)

        try:
            key = (error_type, strategy)

            with self._lock:
                if key not in self._data:
                    self._data[key] = {"success": 0, "failure": 0}

                if success:
                    self._data[key]["success"] += 1
                else:
                    self._data[key]["failure"] += 1

                self._order.append((key, bool(success)))

                if len(self._order) > self.MAX_HISTORY:
                    old_key, old_success = self._order.pop(0)

                    if old_key in self._data:
                        if old_success:
                            self._data[old_key]["success"] = max(0, self._data[old_key]["success"] - 1)
                        else:
                            self._data[old_key]["failure"] = max(0, self._data[old_key]["failure"] - 1)

                        if self._data[old_key]["success"] == 0 and self._data[old_key]["failure"] == 0:
                            self._data.pop(old_key, None)

        except Exception:
            pass

    def _compute_score(self, success, failure):
        total = success + failure
        if total == 0:
            return 0
        return (success + 1) / (total + 2)

    def score(self, error_type, strategy):
        try:
            key = (self._normalize(error_type), self._normalize(strategy))

            with self._lock:
                stats = self._data.get(key)

            if not stats:
                return 0

            return self._compute_score(
                stats.get("success", 0),
                stats.get("failure", 0)
            )

        except Exception:
            return 0

    def rank(self, error_type, strategies):
        if not isinstance(strategies, list):
            return []

        try:
            error_type = self._normalize(error_type)

            with self._lock:
                data_snapshot = dict(self._data)

            def _score_local(strategy):
                if not isinstance(strategy, str):
                    return 0

                key = (error_type, self._normalize(strategy))
                stats = data_snapshot.get(key)

                if not stats:
                    return 0

                return self._compute_score(
                    stats.get("success", 0),
                    stats.get("failure", 0)
                )

            return sorted(strategies, key=_score_local, reverse=True)

        except Exception:
            return strategies