import threading
import time

from core.functions.logging.logger import log_info, log_error

# Optional imports (fail-safe)
try:
    from .decision_engine import DecisionEngine
except Exception:
    DecisionEngine = None

try:
    from .agent_council import AgentCouncil
except Exception:
    AgentCouncil = None

try:
    from .execution_supervisor import ExecutionSupervisor
except Exception:
    ExecutionSupervisor = None

try:
    from .goal_translator import GoalTranslator
except Exception:
    GoalTranslator = None

try:
    from ..intelligence.intelligence_fusion import IntelligenceFusion
except Exception:
    IntelligenceFusion = None
try:
    from .evolution_guard import EvolutionGuard
except Exception:
    EvolutionGuard = None
try:
    from ..v5.graph_reasoner import GraphReasoner
except Exception:
    GraphReasoner = None

try:
    from ..v5.architecture_mutator import ArchitectureMutator
except Exception:
    ArchitectureMutator = None

try:
    from ..v6.project_evolver import ProjectEvolver
except Exception:
    ProjectEvolver = None
try:
    from .self_modification_engine import SelfModificationEngine
except Exception:
    SelfModificationEngine = None

class SystemOrchestrator:
    """
    CENTRAL BRAIN OF CODE GENERATOR

    Responsibilities:
    - Collect intelligence
    - Translate goals → tasks
    - Run agent council (decision making)
    - Execute tasks safely
    - Maintain system loop
    """

    def __init__(self):
        self._lock = threading.Lock()
        self._running = False
        self._last_evolution_time = 0
        try:
            self.decision_engine = DecisionEngine() if DecisionEngine else None
        except Exception as e:
            log_error(f"[ORCHESTRATOR] DecisionEngine init failed → {e}")
            self.decision_engine = None

        try:
            self.council = AgentCouncil() if AgentCouncil else None
        except Exception as e:
            log_error(f"[ORCHESTRATOR] AgentCouncil init failed → {e}")
            self.council = None

        try:
            self.executor = ExecutionSupervisor() if ExecutionSupervisor else None
        except Exception as e:
            log_error(f"[ORCHESTRATOR] ExecutionSupervisor init failed → {e}")
            self.executor = None

        try:
            self.goal_translator = GoalTranslator() if GoalTranslator else None
        except Exception as e:
            log_error(f"[ORCHESTRATOR] GoalTranslator init failed → {e}")
            self.goal_translator = None

        try:
            self.intelligence = IntelligenceFusion() if IntelligenceFusion else None
        except Exception as e:
            log_error(f"[ORCHESTRATOR] IntelligenceFusion init failed → {e}")
            self.intelligence = None
        try:
            self.guard = EvolutionGuard() if EvolutionGuard else None
        except Exception as e:
            log_error(f"[ORCHESTRATOR] EvolutionGuard init failed → {e}")
            self.guard = None
            
        try:
            self.graph_reasoner = GraphReasoner() if GraphReasoner else None
        except Exception as e:
            log_error(f"[ORCHESTRATOR] GraphReasoner init failed → {e}")
            self.graph_reasoner = None

        try:
            self.mutator = ArchitectureMutator() if ArchitectureMutator else None
        except Exception as e:
            log_error(f"[ORCHESTRATOR] Mutator init failed → {e}")
            self.mutator = None

        try:
            self.project_evolver = ProjectEvolver() if ProjectEvolver else None
        except Exception as e:
            log_error(f"[ORCHESTRATOR] ProjectEvolver init failed → {e}")
            self.project_evolver = None
            
        # ---- SHARE STRATEGY (CRITICAL FIX) ----
        if self.executor and self.decision_engine:
            if hasattr(self.executor, "strategy") and hasattr(self.decision_engine, "strategy"):
                self.executor.strategy = self.decision_engine.strategy
        
        try:
            self.self_modifier = SelfModificationEngine() if SelfModificationEngine else None
        except Exception as e:
            log_error(f"[ORCHESTRATOR] SelfModificationEngine init failed → {e}")
            self.self_modifier = None
            
            

            
    # =========================
    # MAIN LOOP CONTROL
    # =========================

    def start(self):
        if self._running:
            return

        self._running = True
        thread = threading.Thread(target=self._loop, daemon=True)
        thread.start()

        log_info("[ORCHESTRATOR] Started")

    def stop(self):
        self._running = False
        log_info("[ORCHESTRATOR] Stopped")

    # =========================
    # CORE LOOP
    # =========================

    def _loop(self):
        while self._running:
            try:
                self._cycle()
            except Exception as e:
                log_error(f"[ORCHESTRATOR] Cycle failed → {e}")

            time.sleep(1.5)  # controlled pacing

    # =========================
    # CORE THINKING CYCLE
    # =========================

    def _cycle(self):
        """
        1. Gather intelligence
        2. Translate goals → tasks
        3. Make decision (council + engine)
        4. Execute
        """

        # STEP 1: Intelligence
        signals = self._collect_intelligence()

        # STEP 2: Goals → Tasks
        tasks = self._generate_tasks(signals)

        if not tasks:
            return

        # STEP 3: Decision
        decision = self._decide(tasks, signals)

        if not decision:
            return

        # STEP 4: Execute
        result = self._execute(decision)

        # ---- EVOLUTION PIPELINE (ONLY IF EXECUTED) ----
        if result:
            self._evolve(signals)

    # =========================
    # STEPS
    # =========================

    def _collect_intelligence(self):
        try:
            if not self.intelligence:
                return {}

            signals = self.intelligence.collect()
            if not isinstance(signals, dict):
                signals = {}

            # ---- MERGE AWARENESS ----
            try:
                if self.executor and hasattr(self.executor, "get_system_state"):
                    awareness = self.executor.get_system_state()
                    if isinstance(awareness, dict):
                        signals.update(awareness)
            except Exception:
                pass

            return signals
        except Exception as e:
            log_error(f"[ORCHESTRATOR] Intelligence failed → {e}")
            return {}

    def _generate_tasks(self, signals):
        try:
            if not self.goal_translator:
                return []

            return self.goal_translator.translate(signals)
        except Exception as e:
            log_error(f"[ORCHESTRATOR] Goal translation failed → {e}")
            return []

    def _decide(self, tasks, signals):
        try:
            # Priority: council > decision engine

            if self.council:
                decision = self.council.evaluate(tasks, signals)
                if decision:
                    return decision

            if self.decision_engine:
                return self.decision_engine.decide(tasks, signals)

            return None

        except Exception as e:
            log_error(f"[ORCHESTRATOR] Decision failed → {e}")
            return None

    def _execute(self, decision):
        try:
            if not self.executor:
                return False

            # ---- GUARD VALIDATION ----
            if self.guard and not self.guard.validate(decision):
                log_error("[ORCHESTRATOR] Blocked by EvolutionGuard")
                return False

            return self.executor.execute(decision)

        except Exception as e:
            log_error(f"[ORCHESTRATOR] Execution failed → {e}")
            return False

    # =========================
    # EXTERNAL ENTRY
    # =========================

    def trigger_once(self, signals=None):
        """
        Manual execution trigger (for API or testing)
        """
        try:
            signals = signals or self._collect_intelligence()
            tasks = self._generate_tasks(signals)
            decision = self._decide(tasks, signals)

            if decision:
                self._execute(decision)

            return True

        except Exception as e:
            log_error(f"[ORCHESTRATOR] Trigger failed → {e}")
            return False
    
    def _evolve(self, signals):
        # ---- EVOLUTION COOLDOWN ----
        if time.time() - self._last_evolution_time < 10:
            return
        
        try:
            if not signals:
                return

            # ---- MINIMAL SYSTEM MAP ----
            system_map = {
                "nodes": ["decision", "execution", "memory", "intelligence"],
                "edges": [
                    {"from": "decision", "to": "execution", "weight": 1},
                    {"from": "execution", "to": "memory", "weight": 0.8},
                    {"from": "memory", "to": "decision", "weight": 0.6},
                    {"from": "intelligence", "to": "decision", "weight": 0.9},
                ]
            }

            # ---- GRAPH ----
            graph_data = {}
            if self.graph_reasoner:
                graph_data = self.graph_reasoner.analyze(system_map)

            # ---- STRATEGY ----
            strategy = {}
            try:
                if self.decision_engine and hasattr(self.decision_engine, "_last_strategy"):
                    strategy = self.decision_engine._last_strategy
            except Exception:
                pass

            # ---- EVOLUTION DECISION ----
            evolution = {}
            if self.project_evolver:
                evolution = self.project_evolver.evolve(
                    signals=signals,
                    graph_data=graph_data,
                    strategy=strategy
                )

            if not isinstance(evolution, dict):
                return

            if not evolution.get("evolve"):
                return

            # ---- MUTATION ----
            if self.mutator:
                mutations = self.mutator.mutate(signals, graph_data)

                if not isinstance(mutations, dict):
                    mutations = {}

                # ---- APPLY SAFE MODIFICATIONS ----
                if self.self_modifier:
                    for m in mutations.get("mutations", []):
                        try:
                            self.self_modifier.apply_modification(m)
                        except Exception:
                            pass
                log_info(f"[ORCHESTRATOR] Evolution triggered → {mutations}")

            self._last_evolution_time = time.time()

        except Exception as e:
            log_error(f"[ORCHESTRATOR] Evolution failed → {e}")
            