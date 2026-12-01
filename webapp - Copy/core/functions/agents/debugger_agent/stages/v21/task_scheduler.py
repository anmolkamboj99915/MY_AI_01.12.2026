import threading
from core.functions.logging.logger import log_info, log_error

from .project_queue import ProjectQueue
from .worker_pool import WorkerPool


class TaskScheduler:
    """
    Stage-21: Task Scheduler
    """

    def __init__(
        self,
        handler,
        max_workers=3,
        queue_size=1000,
        retry_limit=2
    ):
        self.handler = handler

        if not callable(getattr(handler, "handle", None)):
            raise ValueError("handler must implement 'handle(task)'")

        self.queue = ProjectQueue(max_size=queue_size)
        self.pool = WorkerPool(
            queue=self.queue,
            handler=self.handler,
            max_workers=max_workers,
            retry_limit=retry_limit
        )

        self._started = False
        self._lock = threading.RLock()

    def start(self):
        try:
            with self._lock:
                if self._started:
                    return

                self.pool.start()
                self._started = True

                log_info("[SCHEDULER] Started")

        except Exception as e:
            log_error(f"[SCHEDULER] start failed → {e}")

    def stop(self):
        try:
            with self._lock:
                if not self._started:
                    return

                self.pool.stop()
                self._started = False

                log_info("[SCHEDULER] Stopped")

        except Exception as e:
            log_error(f"[SCHEDULER] stop failed → {e}")

    def submit(self, project_path, files=None, features=None, priority=5):
        try:
            if not project_path:
                return False

            task = {
                "project_path": project_path,
                "files": files or [],
                "features": features or [],
                "priority": self._to_int(priority, 5),
                "retries": 0
            }

            success = self.queue.enqueue(task)

            if success:
                log_info(f"[SCHEDULER] Task submitted → {project_path}")
            else:
                log_error(f"[SCHEDULER] Task rejected → {project_path}")

            return success

        except Exception as e:
            log_error(f"[SCHEDULER] submit failed → {e}")
            return False

    def get_queue_size(self):
        try:
            return self.queue.size()
        except Exception:
            return 0

    def is_running(self):
        try:
            return self._started
        except Exception:
            return False

    def _to_int(self, value, default=0):
        try:
            return int(value)
        except Exception:
            return default