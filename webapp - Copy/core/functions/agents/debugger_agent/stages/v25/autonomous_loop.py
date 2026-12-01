import time
import threading
from core.functions.logging.logger import log_info, log_error


class AutonomousLoop:
    def __init__(self, agent, task_generator, evolution_engine, interval=15):
        self.agent = agent
        self.task_generator = task_generator
        self.evolution_engine = evolution_engine
        self.interval = max(interval, 5)
        self.running = False
        self._thread = None

    def start(self):
        if self.running:
            return

        self.running = True
        log_info("[STAGE25] Autonomous loop started")

        while self.running:
            try:
                self._run_cycle()
            except Exception as e:
                log_error(f"[STAGE25] Loop cycle failed → {e}")

            time.sleep(self.interval)

        log_info("[STAGE25] Autonomous loop stopped")

    def start_async(self):
        if self.running:
            return

        try:
            if self._thread and self._thread.is_alive():
                return
        except Exception:
            pass

        self.running = True

        self._thread = threading.Thread(
            target=self.start,
            daemon=True
        )
        self._thread.start()

    def stop(self):
        self.running = False

        try:
            if self._thread and self._thread.is_alive():
                self._thread.join(timeout=2)
        except Exception:
            pass

    def _run_cycle(self):
        tasks = []

        try:
            tasks = self.task_generator.generate()
        except Exception as e:
            log_error(f"[STAGE25] Task generation failed → {e}")
            return

        if not tasks:
            return

        log_info(f"[STAGE25] Generated {len(tasks)} tasks")

        for task in tasks[:5]:
            try:
                result = self._execute_task(task)
                self._learn(task, result)

            except Exception as e:
                log_error(f"[STAGE25] Task execution failed → {e}")

    def _execute_task(self, task):
        if not isinstance(task, dict):
            return {"issues": [], "fixes": []}

        project_path = task.get("project_path")
        files = task.get("files")

        if not project_path and not files:
            return {"issues": [], "fixes": []}

        try:
            result = self.agent.analyze(
                project_path,
                files=files
            )

            if not isinstance(result, dict):
                return {"issues": [], "fixes": []}

            return result

        except Exception as e:
            log_error(f"[STAGE25] Agent execution failed → {e}")
            return {"issues": [], "fixes": []}

    def _learn(self, task, result):
        try:
            if not isinstance(result, dict):
                return

            self.evolution_engine.learn(task, result)

        except Exception as e:
            log_error(f"[STAGE25] Learning failed → {e}")