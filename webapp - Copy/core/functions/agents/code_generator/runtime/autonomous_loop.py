import threading
import time

from core.functions.logging.logger import log_info, log_error

try:
    from core.functions.memory.planner_agent_memory.planner_memory.project_registry import load_registry
except Exception:
    def load_registry():
        return []

# v4 systems
try:
    from ..v4.multi_agent_loop import MultiAgentLoop
except Exception:
    MultiAgentLoop = None

try:
    from ..strategy.adaptive_strategy import AdaptiveStrategy
except Exception:
    AdaptiveStrategy = None
try:
    from .intelligence_expander import IntelligenceExpander
except Exception:
    IntelligenceExpander = None

try:
    from .feature_discovery_engine import FeatureDiscoveryEngine
except Exception:
    FeatureDiscoveryEngine = None

class AutonomousLoop:
    """
    Stage-4 Autonomous Loop

    Fully autonomous runtime system that:
    - Continuously scans projects
    - Runs multi-agent generation loop
    - Applies adaptive strategy
    - Self-improves over time

    SAFE:
    - Non-blocking
    - Threaded
    - Controlled execution
    """

    def __init__(self, generator=None, interval=120):
        self.generator = generator
        self.interval = max(int(interval), 30)

        self.multi_loop = MultiAgentLoop(generator) if MultiAgentLoop else None
        self.strategy = AdaptiveStrategy() if AdaptiveStrategy else None

        self._running = False
        self._thread = None
        self._stop_event = threading.Event()
        self._lock = threading.Lock()
        
        try:
            self.expander = IntelligenceExpander() if IntelligenceExpander else None
        except Exception:
            self.expander = None

        try:
            self.discovery = FeatureDiscoveryEngine() if FeatureDiscoveryEngine else None
        except Exception:
            self.discovery = None
            
        self.queue_manager = None

        self._last_run = {}

    # ---------------------------
    # LIFECYCLE
    # ---------------------------

    def start(self):
        if not self.generator:
            log_error("[AUTONOMOUS] Generator missing")
            return

        with self._lock:
            if self._running:
                log_info("[AUTONOMOUS] Already running")
                return

            self._running = True
            self._stop_event.clear()

            self._thread = threading.Thread(
                target=self._loop,
                daemon=True
            )
            self._thread.start()

        log_info("[AUTONOMOUS] Started")
        
        

    def stop(self):
        with self._lock:
            self._running = False
            self._stop_event.set()

        if self._thread:
            self._thread.join(timeout=5)

        log_info("[AUTONOMOUS] Stopped")

    # ---------------------------
    # MAIN LOOP
    # ---------------------------

    def _loop(self):
        while not self._stop_event.is_set():
            try:
                self._run_cycle()
            except Exception as e:
                log_error(f"[AUTONOMOUS] Cycle failed → {e}")

            self._stop_event.wait(self.interval)

    # ---------------------------
    # CORE EXECUTION
    # ---------------------------

    def _run_cycle(self):
        projects = load_registry()

        if not isinstance(projects, list) or not projects:
            log_info("[AUTONOMOUS] No projects found")
            return

        for project in projects[:5]:  # limit load
            try:
                self._process_project(project)
            except Exception as e:
                log_error(f"[AUTONOMOUS] Project failed → {e}")

    # ---------------------------
    # PROJECT PROCESSING
    # ---------------------------

    def _process_project(self, project):
        if not isinstance(project, dict):
            return

        project_name = project.get("project_name")
        if not project_name:
            return

        # rate limiting
        now = time.time()

        with self._lock:
            last = self._last_run.get(project_name, 0)

            if now - last < self.interval:
                return

            self._last_run[project_name] = now

        log_info(f"[AUTONOMOUS] Processing → {project_name}")

        # ---------------------------
        # PREPARE PLAN
        # ---------------------------
        plan = {
            "project_name": project_name,
            "files": project.get("files", []),
            "metadata": {
                "features": project.get("features", [])
            }
        }

        project_root = project.get("project_root")

        # ---------------------------
        # ADAPT STRATEGY (LIGHT)
        # ---------------------------
        strategy_hints = []

        try:
            if self.strategy:
                strategy_hints = self.strategy.quick_adjust(plan, {})
        except Exception as e:
            log_error(f"[AUTONOMOUS] Strategy adjust failed → {e}")

        context = {
            "features": project.get("features", []),
            "strategy_hints": strategy_hints
        }

        # ---------------------------
        # MULTI AGENT LOOP
        # ---------------------------
        generation_success = False

        try:
            result = None

            if self.multi_loop:
                result = self.multi_loop.run(
                    plan=plan,
                    project_prompt=f"Autonomous improvement for {project_name}",
                    project_context=context,
                    project_root=project_root,
                    max_cycles=2
                )
            else:
                result = self.generator.generate_project(
                    plan=plan,
                    project_prompt=f"Autonomous fallback for {project_name}",
                    project_context=context,
                    project_root=project_root
                )

            # ✅ Only mark success if something meaningful returned
            if isinstance(result, dict) and result.get("success") is True:
                generation_success = True

        except Exception as e:
            log_error(f"[AUTONOMOUS] Generation failed → {e}")
        
        
        # 🔥 AUTONOMOUS INTELLIGENCE (CORRECT LOCATION)
        if generation_success:
            try:
                features = project.get("features", [])

                # -------------------------
                # EXPANSION TASKS
                # -------------------------
                if self.expander:
                    tasks = self.expander.generate_expansion_tasks(features)

                    for t in tasks:
                        if self.queue_manager:
                            self.queue_manager.add_task({
                                "type": "system_expansion",
                                "task": t.get("task"),
                                "description": t.get("description"),
                                "priority": t.get("priority", "low")
                            })
                            
                        else:
                            log_info("[AUTONOMOUS] Queue manager not available, skipping task")

                # -------------------------
                # FEATURE DISCOVERY
                # -------------------------
                if self.discovery:
                    new_features = self.discovery.discover_features(features)

                    for f in new_features[:3]:
                        if self.queue_manager:
                            self.queue_manager.add_task({
                                "type": "feature_expansion",
                                "feature": f.get("feature"),
                                "priority": "low"
                            })
                            
                        else:
                            log_info("[AUTONOMOUS] Queue manager not available, skipping task")
                            

            except Exception as e:
                log_error(f"[AUTO_LOOP] Autonomous intelligence failed → {e}")

    # ---------------------------
    # MANUAL TRIGGER
    # ---------------------------

    def run_once(self):
        """
        Run single cycle manually
        """
        try:
            self._run_cycle()
        except Exception as e:
            log_error(f"[AUTONOMOUS] run_once failed → {e}")