from core.functions.logging.logger import log_info, log_error
import threading

from ..runtime import (
    CodegenDaemon,
    EnhancementEngine,
    RefactorEngine,
    QueueManager
)

class EvolutionController:
    """
    Stage-3 Evolution Controller
    Makes CodeGenerator autonomous + self-improving
    """

    def __init__(self, generator=None, interval=120):
        self.generator = generator
        self.interval = max(int(interval), 30)

        self.daemon = CodegenDaemon(generator)
        self.enhancer = EnhancementEngine()
        self.refactor = RefactorEngine()
        self.queue = QueueManager()

        self._running = False
        self._thread = None
        self._stop_event = threading.Event()

    # ---------------------------
    # START / STOP
    # ---------------------------

    def start(self):
        if not self.generator:
            log_error("[EVOLUTION] Generator missing")
            return

        if self._running:
            log_info("[EVOLUTION] Already running")
            return

        self._running = True
        self._stop_event.clear()

        self.daemon.start()

        self._thread = threading.Thread(target=self._loop, daemon=True)
        self._thread.start()

        log_info("[EVOLUTION] Started")

    def stop(self):
        self._running = False
        self._stop_event.set()

        self.daemon.stop()

        if self._thread:
            self._thread.join(timeout=5)

        log_info("[EVOLUTION] Stopped")

    # ---------------------------
    # MAIN LOOP
    # ---------------------------

    def _loop(self):
        while not self._stop_event.is_set():
            try:
                self._run_cycle()
            except Exception as e:
                log_error(f"[EVOLUTION] Cycle failed → {e}")

            self._stop_event.wait(self.interval)

    # ---------------------------
    # CORE EVOLUTION LOGIC
    # ---------------------------

    def _run_cycle(self):
        projects = self._load_projects()

        if not projects:
            log_info("[EVOLUTION] No projects found")
            return

        for project in projects[:5]:
            try:
                self._evolve_project(project)
            except Exception as e:
                log_error(f"[EVOLUTION] Project evolve failed → {e}")

        self._process_queue()

    # ---------------------------
    # PROJECT EVOLUTION
    # ---------------------------

    def _evolve_project(self, project):
        if not isinstance(project, dict):
            return

        project_name = project.get("project_name")

        log_info(f"[EVOLUTION] Evolving → {project_name}")

        # 1️⃣ Detect missing enhancements
        enhancements = self.enhancer.detect_enhancements(project)

        # 2️⃣ Map enhancements → files
        files = self.enhancer.map_to_files(enhancements)

        # 3️⃣ Add to queue
        for f in files:
            self.queue.add({
                "project_name": project_name,
                "file_path": f,
                "project": project
            })

        # 4️⃣ Refactor suggestions
        issues = self.refactor.analyze(project)
        suggestions = self.refactor.suggest(issues)

        if suggestions:
            log_info(f"[EVOLUTION] Refactor hints → {len(suggestions)}")

    # ---------------------------
    # QUEUE PROCESSING
    # ---------------------------

    def _process_queue(self):
        while self.queue.size() > 0:
            item = self.queue.get_next()
            if not item:
                return

            try:
                self._process_item(item)
                self.queue.mark_done(item)

            except Exception as e:
                log_error(f"[EVOLUTION] Queue item failed → {e}")
                self.queue.mark_failed(item, retry=True)

    def _process_item(self, item):
        project = item.get("project")
        file_path = item.get("file_path")

        if not project or not file_path:
            return

        log_info(f"[EVOLUTION] Generating enhancement → {file_path}")
        metadata = project.get("metadata", {}) if isinstance(project.get("metadata"), dict) else {}
        features = metadata.get("features", []) if isinstance(metadata.get("features"), list) else []

        self.generator.generate_code(
            file_path=file_path,
            project_prompt=f"Enhancement for {project.get('project_name')}",
            project_context={"features": features},
            project_root=project.get("project_root"),
            plan=project
        )

    # ---------------------------
    # PROJECT SOURCE
    # ---------------------------

    def _load_projects(self):
        try:
            from core.functions.memory.planner_agent_memory.planner_memory.project_registry import load_registry
            data = load_registry()
            return data if isinstance(data, list) else []
        except Exception as e:
            log_error(f"[EVOLUTION] Registry load failed → {e}")
            return []