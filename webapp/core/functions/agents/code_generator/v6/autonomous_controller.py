from core.functions.logging.logger import log_info, log_error
import threading

from .goal_engine import GoalEngine
from .task_planner import TaskPlanner
from .execution_loop import ExecutionLoop
from .self_expansion_engine import SelfExpansionEngine
from .prioritizer import Prioritizer

try:
    from ..v5.evolution_orchestrator import EvolutionOrchestrator
except Exception:
    EvolutionOrchestrator = None


class AutonomousController:
    """
    Stage-6 Autonomous Controller

    Controls:
    - Goal selection
    - Task planning
    - Execution loop
    - Expansion decisions
    - Continuous improvement

    Fully autonomous system runner
    """

    def __init__(self, generator=None, interval=60):
        self.generator = generator
        self.interval = max(int(interval), 10)

        # Core components
        self.goal_engine = GoalEngine()
        self.planner = TaskPlanner()
        self.executor = ExecutionLoop(generator)
        self.expander = SelfExpansionEngine()
        self.prioritizer = Prioritizer()

        self.evolution = EvolutionOrchestrator() if EvolutionOrchestrator else None

        # Runtime
        self._running = False
        self._thread = None
        self._stop_event = threading.Event()

    # ---------------------------
    # LIFECYCLE
    # ---------------------------

    def start(self):
        if not self.generator:
            log_error("[AUTO] Generator missing")
            return

        if self._running:
            log_info("[AUTO] Already running")
            return

        self._running = True
        self._stop_event.clear()

        self._thread = threading.Thread(target=self._loop, daemon=True)
        self._thread.start()

        log_info("[AUTO] Autonomous system started")

    def stop(self):
        self._running = False
        self._stop_event.set()

        if self._thread:
            self._thread.join(timeout=5)

        log_info("[AUTO] Autonomous system stopped")

    # ---------------------------
    # MAIN LOOP
    # ---------------------------

    def _loop(self):
        while not self._stop_event.is_set():
            try:
                self._cycle()
            except Exception as e:
                log_error(f"[AUTO] Cycle failed → {e}")

            for _ in range(self.interval):
                if self._stop_event.is_set():
                    break
                self._stop_event.wait(1)

    # ---------------------------
    # SINGLE CYCLE
    # ---------------------------

    def _cycle(self):
        """
        One full autonomous cycle
        """

        # ---------------------------
        # STEP 1: GET GOALS
        # ---------------------------
        goals = self.goal_engine.get_goals()

        if not isinstance(goals, (list, tuple)):
            return

        if not goals:
            log_info("[AUTO] No goals available")
            return

        # ---------------------------
        # STEP 2: PRIORITIZE
        # ---------------------------
        goals = self.prioritizer.rank(goals)
        
        if not isinstance(goals, (list, tuple)):
            return

        # limit processing
        goals = goals[:3]

        # ---------------------------
        # STEP 3: PROCESS GOALS
        # ---------------------------
        for goal in goals:
            try:
                self._process_goal(goal)
            except Exception as e:
                log_error(f"[AUTO] Goal failed → {e}")

    # ---------------------------
    # PROCESS SINGLE GOAL
    # ---------------------------

    def _process_goal(self, goal):
        """
        Full goal execution pipeline
        """

        # ---------------------------
        # PLAN TASKS
        # ---------------------------
        tasks = self.planner.plan(goal)

        if not isinstance(tasks, (list, tuple)):
            return

        if not tasks:
            log_info("[AUTO] No tasks generated for goal")
            return

        # prioritize tasks
        tasks = self.prioritizer.rank(tasks)
        if not isinstance(tasks, (list, tuple)):
            return
        tasks = tasks[:5]

        for task in tasks:
            try:
                result = self._execute_task(task)

                # ---------------------------
                # EXPANSION DECISION
                # ---------------------------
                if self.evolution and result:
                    if self.evolution.should_expand(result):
                        self._expand(task, result)

            except Exception as e:
                log_error(f"[AUTO] Task failed → {e}")

    # ---------------------------
    # EXECUTE TASK
    # ---------------------------

    def _execute_task(self, task):
        """
        Runs generation + evaluation loop
        """

        result = self.executor.run(task)

        if not isinstance(result, dict):
            return None

        # ---------------------------
        # EVOLUTION PROCESSING
        # ---------------------------
        if self.evolution:
            try:
                evo_result = self.evolution.process(
                    code=result.get("code"),
                    prompt=result.get("prompt"),
                    feedback=result.get("feedback"),
                    context=result.get("context")
                )

                if isinstance(evo_result, dict):
                    return evo_result

            except Exception as e:
                log_error(f"[AUTO] Evolution failed → {e}")

        return result

    # ---------------------------
    # EXPANSION
    # ---------------------------

    def _expand(self, task, result):
        try:
            if not isinstance(task, dict):
                return

            project = task.get("project")
            
            if not isinstance(project, dict):
                return

            log_info("[AUTO] Triggering expansion")

            self.expander.expand(project, result)

        except Exception as e:
            log_error(f"[AUTO] Expansion failed → {e}")