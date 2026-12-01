import time
from collections import deque
from itertools import islice


class Observability:
    """
    Tracks system behavior, metrics, and execution flow.
    """

    MAX_EVENTS = 5000

    def __init__(self):
        self.start_time = time.time()
        self.events = deque(maxlen=self.MAX_EVENTS)

        self.metrics = {
            "files_processed": 0,
            "fix_attempts": 0,
            "fix_success": 0,
            "fix_failed": 0
        }

    def log_event(self, name, data=None):
        try:
            now = time.time()

            self.events.append({
                "time": now,
                "elapsed": round(now - self.start_time, 4),
                "event": name,
                "data": data or {}
            })

        except Exception:
            pass

    def increment(self, key, value=1):
        try:
            if key not in self.metrics:
                self.metrics[key] = 0
            self.metrics[key] += value
        except Exception:
            pass

    def record_file(self, success):
        try:
            self.metrics["files_processed"] += 1

            if success is True:
                self.metrics["fix_success"] += 1
            elif success is False:
                self.metrics["fix_failed"] += 1

        except Exception:
            pass

    def record_attempt(self):
        try:
            self.metrics["fix_attempts"] += 1
        except Exception:
            pass

    def summary(self):
        try:
            duration = time.time() - self.start_time

            return {
                "duration_sec": round(duration, 2),
                "metrics": dict(self.metrics),
                "events_count": len(self.events)
            }
        except Exception:
            return {
                "duration_sec": 0,
                "metrics": {},
                "events_count": 0
            }

    def last_events(self, n=10):
        try:
            return list(islice(self.events, max(0, len(self.events) - n), len(self.events)))
        except Exception:
            return []