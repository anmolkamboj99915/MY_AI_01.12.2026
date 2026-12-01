import time
import threading

from core.functions.logging.logger import log_info, log_error


class TaskMemory:
    """
    TASK MEMORY ENGINE

    PURPOSE:
    - Prevent infinite loops
    - Track retries and failures
    - Control execution frequency

    DESIGN:
    - In-memory
    - Thread-safe
    - Lightweight
    """

    def __init__(self, max_retries=3, cooldown=5):
        self.max_retries = int(max_retries)
        self.cooldown = float(cooldown)

        self._store = {}
        self._lock = threading.Lock()

    # =========================
    # MAIN CHECK
    # =========================

    def should_execute(self, task):
        """
        Decide whether task should run
        """
        try:
            key = self._build_key(task)

            with self._lock:
                data = self._store.get(key)

                if not data:
                    return True

                # retry limit
                if data["failures"] >= self.max_retries:
                    log_info(f"[TASK_MEMORY] Blocked (max retries) → {key}")
                    return False

                # cooldown check
                if time.time() - data["last_run"] < self.cooldown:
                    log_info(f"[TASK_MEMORY] Cooldown active → {key}")
                    return False

                return True

        except Exception as e:
            log_error(f"[TASK_MEMORY] should_execute failed → {e}")
            return True  # fail-safe

    # =========================
    # UPDATE AFTER EXECUTION
    # =========================

    def record_success(self, task):
        try:
            key = self._build_key(task)

            with self._lock:
                self._store[key] = {
                    "count": self._store.get(key, {}).get("count", 0) + 1,
                    "failures": 0,
                    "last_run": time.time()
                }

        except Exception as e:
            log_error(f"[TASK_MEMORY] record_success failed → {e}")

    def record_failure(self, task):
        try:
            key = self._build_key(task)

            with self._lock:
                existing = self._store.get(key, {})

                self._store[key] = {
                    "count": existing.get("count", 0) + 1,
                    "failures": existing.get("failures", 0) + 1,
                    "last_run": time.time()
                }

        except Exception as e:
            log_error(f"[TASK_MEMORY] record_failure failed → {e}")

    # =========================
    # OPTIONAL HELPERS
    # =========================

    def get_stats(self, task):
        try:
            key = self._build_key(task)
            return self._store.get(key, {})
        except Exception:
            return {}

    def reset(self, task=None):
        try:
            with self._lock:
                if task:
                    key = self._build_key(task)
                    self._store.pop(key, None)
                else:
                    self._store.clear()

            log_info("[TASK_MEMORY] Reset complete")

        except Exception as e:
            log_error(f"[TASK_MEMORY] Reset failed → {e}")

    # =========================
    # INTERNAL
    # =========================

    def _build_key(self, task):
        try:
            if not isinstance(task, dict):
                return (str(task), "raw")

            return (
                str(task.get("type") or ""),
                str(task.get("action") or "")
            )
        except Exception:
            return ("unknown", "fallback")