import threading
import heapq
import time
from core.functions.logging.logger import log_error


class ProjectQueue:
    """
    Stage-21: Project Queue (Thread-Safe Priority Queue)
    """

    def __init__(self, max_size=1000):
        self._queue = []
        self._lock = threading.RLock()
        self._counter = 0
        self.max_size = max(int(max_size), 100)

        self._active_keys = set()

    def enqueue(self, task):
        try:
            if not isinstance(task, dict):
                return False

            project_path = task.get("project_path")
            if not project_path:
                return False

            priority = self._to_int(task.get("priority"), 5)
            timestamp = time.time()

            key = self._build_key(task)

            with self._lock:
                if len(self._queue) >= self.max_size:
                    return False

                if key in self._active_keys:
                    return False

                self._active_keys.add(key)

                heapq.heappush(
                    self._queue,
                    (
                        priority,
                        timestamp,
                        self._counter,
                        task
                    )
                )
                self._counter += 1

            return True

        except Exception as e:
            log_error(f"[PROJECT_QUEUE] enqueue failed → {e}")
            return False

    def dequeue(self):
        try:
            with self._lock:
                if not self._queue:
                    return None

                _, _, _, task = heapq.heappop(self._queue)

                key = self._build_key(task)
                self._active_keys.discard(key)

                return task

        except Exception as e:
            log_error(f"[PROJECT_QUEUE] dequeue failed → {e}")
            return None

    def size(self):
        try:
            with self._lock:
                return len(self._queue)
        except Exception:
            return 0

    def is_empty(self):
        return self.size() == 0

    def clear(self):
        try:
            with self._lock:
                self._queue.clear()
                self._active_keys.clear()
        except Exception as e:
            log_error(f"[PROJECT_QUEUE] clear failed → {e}")

    def _build_key(self, task):
        try:
            project = str(task.get("project_path") or "").strip().lower()
            files = tuple(sorted(task.get("files") or []))
            features = tuple(sorted(task.get("features") or []))
            return (project, files, features)
        except Exception:
            return ("unknown",)

    def _to_int(self, value, default=0):
        try:
            return int(value)
        except Exception:
            return default