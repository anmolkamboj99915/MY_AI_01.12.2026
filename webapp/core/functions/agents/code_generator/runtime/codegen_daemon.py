import time
import threading
import os

from core.functions.logging.logger import log_info, log_error

try:
    from core.functions.memory.planner_agent_memory.planner_memory.project_registry import load_registry
except Exception:
    def load_registry():
        return []


class CodegenDaemon:
    """
    Autonomous Code Generator Daemon
    """

    def __init__(self, generator=None, interval=60):
        self.generator = generator
        self.interval = max(int(interval), 10)
        self._running = False
        self._thread = None
        self._lock = threading.Lock()
        self._stop_event = threading.Event()
        self._last_processed = {}

    def start(self):
        if not self.generator:
            log_error("[CODEGEN_DAEMON] Cannot start without generator")
            return

        with self._lock:
            if self._running:
                log_info("[CODEGEN_DAEMON] Already running")
                return

            self._running = True
            self._stop_event.clear()
            self._thread = threading.Thread(target=self._loop, daemon=True)
            self._thread.start()

        log_info("[CODEGEN_DAEMON] Started")

    def stop(self):
        with self._lock:
            self._running = False
            self._stop_event.set()

        if self._thread:
            self._thread.join(timeout=5)

        log_info("[CODEGEN_DAEMON] Stopped")

    def _loop(self):
        while not self._stop_event.is_set():
            try:
                self._run_cycle()
            except Exception as e:
                log_error(f"[CODEGEN_DAEMON] Cycle failed → {e}")

            self._stop_event.wait(self.interval)

    def _run_cycle(self):
        projects = load_registry()

        if not isinstance(projects, list) or not projects:
            log_info("[CODEGEN_DAEMON] No projects found")
            return

        # cleanup stale entries
        active_names = {
            p.get("project_name")
            for p in projects
            if isinstance(p, dict)
        }

        with self._lock:
            self._last_processed = {
                k: v for k, v in self._last_processed.items()
                if any(k.startswith(name + ":") for name in active_names if name)
            }

        for project in projects[:5]:
            try:
                self._process_project(project)
            except Exception as e:
                log_error(f"[CODEGEN_DAEMON] Project processing failed → {e}")

    def _process_project(self, project):
        if not isinstance(project, dict):
            log_error("[CODEGEN_DAEMON] Invalid project format")
            return

        project_name = project.get("project_name")

        if not project_name:
            log_error("[CODEGEN_DAEMON] Missing project name")
            return

        missing_files = self._detect_missing_files(project)

        if not missing_files:
            log_info(f"[CODEGEN_DAEMON] No missing files → {project_name}")
            return

        project_root = project.get("project_root")

        for file_path in missing_files[:5]:
            try:
                key = f"{project_name}:{file_path}"

                now = time.time()

                with self._lock:
                    last = self._last_processed.get(key, 0)

                    if now - last < self.interval:
                        continue

                    self._last_processed[key] = now

                log_info(f"[CODEGEN_DAEMON] Processing → {project_name}:{file_path}")

                # safe path handling
                if isinstance(project_root, str) and project_root.strip():
                    full_path = os.path.join(project_root, file_path)
                else:
                    full_path = file_path

                if os.path.exists(full_path):
                    continue

                self._generate_file(project, file_path)

            except Exception as e:
                log_error(f"[CODEGEN_DAEMON] File generation failed → {file_path} → {e}")

    def _detect_missing_files(self, project):
        try:
            raw_features = project.get("features")
            if not isinstance(raw_features, (list, tuple, set)):
                raw_features = []

            features = [
                str(f).lower().strip()
                for f in raw_features
                if isinstance(f, str)
            ]

            missing = []

            if any(k in features for k in ["api", "rest", "backend"]):
                missing.append("routes.py")

            if any(k in features for k in ["database", "db", "orm"]):
                missing.append("models.py")

            if any(k in features for k in ["auth", "authentication", "login"]):
                missing.append("auth.py")

            # preserve order
            seen = set()
            ordered = []

            for m in missing:
                if m not in seen:
                    seen.add(m)
                    ordered.append(m)

            return ordered

        except Exception as e:
            log_error(f"[CODEGEN_DAEMON] Detection failed → {e}")
            return []

    def _generate_file(self, project, file_path):
        if not self.generator:
            log_error("[CODEGEN_DAEMON] Generator not available")
            return

        try:
            context = {
                "features": project.get("features", []),
                "project_name": project.get("project_name")
            }

            project_root = project.get("project_root")

            result = self.generator.generate_code(
                file_path=file_path,
                project_prompt=f"Project: {project.get('project_name')}",
                project_context=context,
                project_root=project_root,
                plan=project
            )

            if isinstance(result, dict) and result.get("success") is True:
                log_info(f"[CODEGEN_DAEMON] Generated → {file_path}")
            else:
                log_error(f"[CODEGEN_DAEMON] Invalid result → {file_path}")

        except Exception as e:
            log_error(f"[CODEGEN_DAEMON] Generation error → {e}")