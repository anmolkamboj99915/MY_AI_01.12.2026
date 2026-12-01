from core.functions.logging.logger import log_info, log_error

# Optional runtime engines (fail-safe imports)
try:
    from .task_executor import TaskExecutor
except Exception:
    TaskExecutor = None

try:
    from .refactor_engine import RefactorEngine
except Exception:
    RefactorEngine = None

try:
    from .enhancement_engine import EnhancementEngine
except Exception:
    EnhancementEngine = None
try:
    from ..memory.task_memory import TaskMemory
except Exception:
    TaskMemory = None
try:
    from .self_awareness import SelfAwareness
except Exception:
    SelfAwareness = None
try:
    from ..strategy.strategy_evolver import StrategyEvolver
except Exception:
    StrategyEvolver = None

class ExecutionSupervisor:
    """
    EXECUTION SUPERVISOR

    PURPOSE:
    - Execute decisions safely
    - Route actions to correct engines
    - Handle retries and failures

    DESIGN:
    - Fail-safe (never breaks system)
    - Lightweight routing layer
    """

    def __init__(self):
        try:
            self.task_executor = TaskExecutor() if TaskExecutor else None
        except Exception as e:
            log_error(f"[EXECUTOR] TaskExecutor init failed → {e}")
            self.task_executor = None

        try:
            self.refactor_engine = RefactorEngine() if RefactorEngine else None
        except Exception as e:
            log_error(f"[EXECUTOR] RefactorEngine init failed → {e}")
            self.refactor_engine = None

        try:
            self.enhancer = EnhancementEngine() if EnhancementEngine else None
        except Exception as e:
            log_error(f"[EXECUTOR] EnhancementEngine init failed → {e}")
            self.enhancer = None
        try:
            self.task_memory = TaskMemory() if TaskMemory else None
        except Exception as e:
            log_error(f"[EXECUTOR] TaskMemory init failed → {e}")
            self.task_memory = None
        try:
            self.awareness = SelfAwareness() if SelfAwareness else None
        except Exception as e:
            log_error(f"[EXECUTOR] SelfAwareness init failed → {e}")
            self.awareness = None
            
        try:
            self.strategy = StrategyEvolver() if StrategyEvolver else None
        except Exception as e:
            log_error(f"[EXECUTOR] StrategyEvolver init failed → {e}")
            self.strategy = None
            
    # =========================
    # MAIN ENTRY
    # =========================

    def execute(self, decision):
        try:
            if not isinstance(decision, dict):
                return False

            action = str(decision.get("action") or "").strip()
            task = decision.get("task")
            if not isinstance(task, dict):
                task = {}
            
            # ---- TASK MEMORY CHECK ----
            if self.task_memory and not self.task_memory.should_execute(task):
                log_info(f"[EXECUTOR] Skipped (memory block) → {action}")
                return False

            if not action:
                return False

            log_info(f"[EXECUTOR] Executing → {action}")

            result = self._route(action, task)

            if result:
                log_info(f"[EXECUTOR] Success → {action}")
                if self.task_memory:
                    self.task_memory.record_success(task)
                if self.awareness:
                    self.awareness.record(True)
                # ---- REAL LEARNING ----
                if self.strategy:
                    self.strategy.record(task, True)
            else:
                log_error(f"[EXECUTOR] Failed → {action}")
                if self.task_memory:
                    self.task_memory.record_failure(task)
                if self.awareness:
                    self.awareness.record(False)
                # ---- REAL LEARNING ----
                if self.strategy:
                    self.strategy.record(task, False)  
                
            return result

        except Exception as e:
            log_error(f"[EXECUTOR] Execution failed → {e}")
            return False

    # =========================
    # ROUTER
    # =========================

    def _route(self, action, task):
        try:
            # ---- BUG FIX / ANALYSIS ----
            if action == "analyze_and_fix_issues":
                return self._execute_task(task)

            # ---- FEATURE EXPANSION ----
            elif action == "expand_features_from_patterns":
                return self._enhance(task)

            elif action == "explore_new_capabilities":
                return self._enhance(task)

            # ---- OPTIMIZATION / REFACTOR ----
            elif action == "optimize_existing_code":
                return self._refactor(task)

            # ---- DEFAULT FALLBACK ----
            return self._execute_task(task)

        except Exception as e:
            log_error(f"[EXECUTOR] Routing failed → {e}")
            return False

    # =========================
    # EXECUTION HANDLERS
    # =========================

    def _execute_task(self, task):
        try:
            if not self.task_executor:
                return False
            return self.task_executor.execute(task)
        except Exception as e:
            log_error(f"[EXECUTOR] Task execution failed → {e}")
            return False

    def _refactor(self, task):
        try:
            if not self.refactor_engine:
                return False
            return self.refactor_engine.refactor(task)
        except Exception as e:
            log_error(f"[EXECUTOR] Refactor failed → {e}")
            return False

    def _enhance(self, task):
        try:
            if not self.enhancer:
                return False
            return self.enhancer.enhance(task)
        except Exception as e:
            log_error(f"[EXECUTOR] Enhancement failed → {e}")
            return False
    
    def get_system_state(self):
        try:
            if not self.awareness:
                return {}

            return self.awareness.analyze()

        except Exception as e:
            log_error(f"[EXECUTOR] Awareness fetch failed → {e}")
            return {}
        