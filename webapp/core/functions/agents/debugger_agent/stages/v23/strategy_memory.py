from collections import defaultdict
from core.functions.logging.logger import log_error
import threading


class StrategyMemory:
    """
    Stage-23: Strategy Memory

    Tracks performance of different fix strategies over time.

    Learns:
    - which strategies succeed
    - which strategies fail
    - provides scoring signal for policy engine
    """

    def __init__(self):
        self._data = defaultdict(lambda: {
            "success": 0,
            "fail": 0
        })
        self._lock = threading.RLock()

    def record(self, strategy, success):
        try:
            if not strategy:
                return

            with self._lock:
                if success:
                    self._data[strategy]["success"] += 1
                else:
                    self._data[strategy]["fail"] += 1

        except Exception as e:
            log_error(f"[STRATEGY_MEMORY] record failed → {e}")

    def score(self, strategy):
        try:
            if not strategy:
                return 0.5

            with self._lock:
                stats = self._data.get(strategy)

                if not stats:
                    return 0.5

                total = stats["success"] + stats["fail"]

                if total == 0:
                    return 0.5

                return stats["success"] / total

        except Exception as e:
            log_error(f"[STRATEGY_MEMORY] score failed → {e}")
            return 0.5

    def best(self, strategies):
        """
        Return best strategy from given list
        """
        try:
            if not strategies or not isinstance(strategies, list):
                return None

            valid = [s for s in strategies if s]
            if not valid:
                return None

            with self._lock:
                scores = {s: self.score(s) for s in valid}

            return max(scores, key=scores.get)

        except Exception as e:
            log_error(f"[STRATEGY_MEMORY] best selection failed → {e}")
            return None

    def snapshot(self):
        try:
            with self._lock:
                return dict(self._data)
        except Exception:
            return {}