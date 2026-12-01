import threading
import time
from core.functions.logging.logger import log_info, log_error


class WorkerPool:
    """
    Stage-21: Worker Pool
    """

    def __init__(
        self,
        queue,
        handler,
        max_workers=3,
        retry_limit=2,
        idle_sleep=1
    ):
        self.queue = queue
        self.handler = handler

        self.max_workers = max(int(max_workers), 1)
        self.retry_limit = max(int(retry_limit), 0)
        self.idle_sleep = max(float(idle_sleep), 0.1)

        self._workers = []
        self._running = False
        self._lock = threading.RLock()

    def start(self):
        try:
            with self._lock:
                if self._running:
                    return

                self._running = True

                for i in range(self.max_workers):
                    t = threading.Thread(
                        target=self._worker_loop,
                        name=f"DebuggerWorker-{i}",
                        daemon=True
                    )
                    t.start()
                    self._workers.append(t)

                log_info(f"[WORKER_POOL] Started {self.max_workers} workers")

        except Exception as e:
            log_error(f"[WORKER_POOL] start failed → {e}")

    def stop(self):
        try:
            with self._lock:
                self._running = False

            log_info("[WORKER_POOL] Stopping workers...")

        except Exception as e:
            log_error(f"[WORKER_POOL] stop failed → {e}")

    def _worker_loop(self):
        while self._running:
            try:
                task = self.queue.dequeue()

                if not task:
                    time.sleep(self.idle_sleep)
                    continue

                self._execute_task(task)

            except Exception as e:
                log_error(f"[WORKER_POOL] Worker crashed → {e}")
                time.sleep(self.idle_sleep)

    def _execute_task(self, task):
        try:
            if not isinstance(task, dict):
                return

            project_path = task.get("project_path")
            files = task.get("files")
            features = task.get("features")
            retries = self._to_int(task.get("retries"), 0)

            if not project_path:
                return

            log_info(f"[WORKER] Processing → {project_path}")

            result = self.handler.handle(
                project_path,
                files=files,
                features=features
            )

            if isinstance(result, dict):
                errors = result.get("issues", [])
                success = len(errors) == 0
                log_info(f"[WORKER] Completed → success={success}")

        except Exception as e:
            log_error(f"[WORKER] Task failed → {e}")

            try:
                retries = self._to_int(task.get("retries"), 0)

                if retries < self.retry_limit:
                    task["retries"] = retries + 1
                    self.queue.enqueue(task)
                    log_info(f"[WORKER] Retrying ({retries+1}) → {task.get('project_path')}")
            except Exception as retry_err:
                log_error(f"[WORKER] Retry failed → {retry_err}")

    def _to_int(self, value, default=0):
        try:
            return int(value)
        except Exception:
            return default