import threading
from collections import deque
from core.functions.logging.logger import log_info, log_error
try:
    from .task_executor import TaskExecutor
except Exception:
    TaskExecutor = None

class QueueManager:
    """
    CodeGenerator Queue Manager
    """

    def __init__(self, max_retries=2):
        self._queue = deque()
        self._processing = set()
        self._queue_keys = set()
        self._lock = threading.Lock()
        self._retry_counts = {}
        self._max_retries = max_retries
        try:
            self.executor = TaskExecutor() if TaskExecutor else None
        except Exception:
            self.executor = None

    def _normalize(self, item):
        try:
            if not isinstance(item, dict):
                return None

            # 🔥 NEW: HANDLE AUTONOMOUS TASKS
            task_type = str(item.get("type") or "").strip().lower() if isinstance(item, dict) else ""
            if task_type in ("system_expansion", "feature_expansion"):
                identifier = str(item.get("task") or item.get("feature") or "").strip().lower()
                if not identifier:
                    identifier = "generic"
                return (task_type, identifier)

            # EXISTING LOGIC (UNCHANGED)
            name = item.get("project_name")
            file_path = item.get("file_path")

            name = str(name).strip().lower() if name else ""
            file_path = str(file_path).strip().lower() if file_path else ""

            if not name and not file_path:
                return None

            return (name, file_path)

        except Exception:
            return None

    def _format_key(self, key):
        try:
            return f"{key[0]}:{key[1]}"
        except Exception:
            return str(key)

    def add(self, item):
        key = self._normalize(item)

        if not key:
            log_error("[QUEUE] Invalid item")
            return False

        with self._lock:
            # 🔥 ALLOW FEATURE TASK RE-INJECTION (LOW PRIORITY)
            task_type = str(item.get("type") or "").strip().lower() if isinstance(item, dict) else ""

            if task_type != "feature_expansion":
                if key in self._processing or key in self._queue_keys:
                    log_info(f"[QUEUE] Skipped duplicate → {self._format_key(key)}")
                    return False

            self._queue.append(item)

            # 🔥 DO NOT TRACK FEATURE TASKS IN QUEUE KEYS (ALLOW REPEAT)
            if task_type != "feature_expansion":
                self._queue_keys.add(key)
            
        log_info(f"[QUEUE] Added → {self._format_key(key)}")
        return True

    def get_next(self):
        with self._lock:
            while self._queue:
                item = self._queue.popleft()
                key = self._normalize(item)

                if not key:
                    continue

                # 🔥 SAFE DISCARD ONLY IF TRACKED
                if key in self._queue_keys:
                    self._queue_keys.discard(key)
                    
                task_type = str(item.get("type") or "").strip().lower() if isinstance(item, dict) else ""

                # 🔥 DO NOT TRACK FEATURE TASKS IN PROCESSING (ALLOW FREE FLOW)
                if task_type != "feature_expansion":
                    self._processing.add(key)

                # 🔥 HANDLE AUTONOMOUS TASK TYPES (NON-INTRUSIVE)
                if task_type == "system_expansion":
                    log_info(f"[QUEUE] System expansion task → {item.get('task') if isinstance(item, dict) else ''}")
                elif task_type == "feature_expansion":
                    log_info(f"[QUEUE] Feature expansion → {item.get('feature') if isinstance(item, dict) else ''}")

                # 🔥 EXECUTE AUTONOMOUS TASKS (SAFE)
                try:
                    if self.executor and isinstance(item, dict):
                        ttype = str(item.get("type") or "").strip().lower() if isinstance(item, dict) else ""

                        if ttype in ("system_expansion", "feature_expansion"):
                            success = self.executor.execute(item)

                            if success:
                                self.mark_done(item)
                            else:
                                self.mark_failed(item, retry=True)

                            continue  # fetch next real task
                except Exception as e:
                    log_error(f"[QUEUE] Execution failed → {e}")

                return item

            return None

    def mark_done(self, item):
        key = self._normalize(item)
        if not key:
            return

        with self._lock:
            if key in self._processing:
                self._processing.discard(key)
            self._retry_counts.pop(key, None)

        log_info(f"[QUEUE] Completed → {self._format_key(key)}")

    def mark_failed(self, item, retry=False):
        key = self._normalize(item)
        if not key:
            return

        with self._lock:
            if key in self._processing:
                self._processing.discard(key)

            if retry:
                count = self._retry_counts.get(key, 0) + 1
                self._retry_counts[key] = count

                if count <= self._max_retries:
                    task_type = str(item.get("type") or "").strip().lower() if isinstance(item, dict) else ""

                    # 🔥 FEATURE TASKS: DO NOT USE QUEUE KEYS
                    if task_type == "feature_expansion":
                        # 🔥 SOFT LIMIT FOR FEATURE TASK RETRIES
                        if count <= 1:
                            self._queue.append(item)
                            log_info(f"[QUEUE] Retrying feature task ({count}) → {self._format_key(key)}")
                        else:
                            log_info(f"[QUEUE] Feature task retry skipped → {self._format_key(key)}")

                    else:
                        if key not in self._queue_keys:
                            self._queue.append(item)
                            self._queue_keys.add(key)
                            log_info(f"[QUEUE] Retrying ({count}) → {self._format_key(key)}")
                        else:
                            log_info(f"[QUEUE] Retry skipped (already queued) → {self._format_key(key)}")
                else:
                    log_error(f"[QUEUE] Max retries exceeded → {self._format_key(key)}")
            else:
                log_error(f"[QUEUE] Dropped → {self._format_key(key)}")

    def size(self):
        with self._lock:
            return len(self._queue)

    def processing_size(self):
        with self._lock:
            return len(self._processing)

    def clear(self):
        with self._lock:
            self._queue.clear()
            self._processing.clear()
            self._queue_keys.clear()
            self._retry_counts.clear()

        log_info("[QUEUE] Cleared")