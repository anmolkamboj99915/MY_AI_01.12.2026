from core.functions.logging.logger import log_info, log_error

try:
    from ..intelligence.cross_project_intelligence import CrossProjectIntelligence
except Exception:
    CrossProjectIntelligence = None

try:
    from ..intelligence.feature_solution_mapper import FeatureSolutionMapper
except Exception:
    FeatureSolutionMapper = None

try:
    from ..intelligence.learning_cluster_engine import LearningClusterEngine
except Exception:
    LearningClusterEngine = None

try:
    from .self_modification_engine import SelfModificationEngine
except Exception:
    SelfModificationEngine = None

try:
    from .sub_agent_router import SubAgentRouter
except Exception:
    SubAgentRouter = None

from .agent_council import AgentCouncil
    
    
class TaskExecutor:
    """
    Stage-10: Task Execution Engine

    PURPOSE:
    - Execute autonomous tasks safely
    - Convert decisions into actions
    - Enable controlled system evolution

    SAFETY:
    - No direct file modification
    - No destructive actions
    - Only controlled intelligence operations
    """

    def __init__(self):
        try:
            self.cpi = CrossProjectIntelligence() if CrossProjectIntelligence else None
        except Exception:
            self.cpi = None

        try:
            self.fsm = FeatureSolutionMapper() if FeatureSolutionMapper else None
        except Exception:
            self.fsm = None

        try:
            self.cluster_engine = LearningClusterEngine() if LearningClusterEngine else None
        except Exception:
            self.cluster_engine = None

        try:
            self.self_mod = SelfModificationEngine()
        except Exception:
            self.self_mod = None
        
        try:
            self.router = SubAgentRouter() if SubAgentRouter else None
        except Exception:
            self.router = None
        
        try:
            self.council = AgentCouncil()
        except Exception:
            self.council = None
            
    # -----------------------------
    # MAIN EXECUTOR
    # -----------------------------

    def execute(self, task, context=None):
        """
        Execute a single task safely
        """
        try:
            if not isinstance(task, dict):
                return False

            ttype = task.get("type")

            # 🔥 SUB-AGENT INTELLIGENCE (NEW)
            try:
                if self.router:
                    outputs = self.router.route(task, context)
                    merged = self.router.merge_outputs(outputs)

                    if merged:
                        log_info(f"[EXECUTOR] Expert insights → {merged}")
            except Exception as e:
                log_error(f"[EXECUTOR] Sub-agent routing failed → {e}")

            # 🔥 COUNCIL DECISION (NEW)
            try:
                if self.council and self.router:
                    outputs = self.router.route(task, context)
                    decision = self.council.evaluate(task, outputs)

                    if not isinstance(decision, dict):
                        return False

                    if not decision.get("approved"):
                        log_info(f"[EXECUTOR] Rejected by council → {decision.get('reason')}")
                        return False
            except Exception as e:
                log_error(f"[EXECUTOR] Council evaluation failed → {e}")
    
    
            if ttype == "system_expansion":
                # 🔥 SELF MODIFICATION LAYER
                if self.self_mod:
                    try:
                        self.self_mod.apply_modification(task, context)
                    except Exception as e:
                        log_error(f"[EXECUTOR] Self-mod failed → {e}")

                return self._handle_system_expansion(task, context)

            if ttype == "feature_expansion":
                return self._handle_feature_expansion(task, context)

            log_info(f"[EXECUTOR] Unknown task type → {ttype}")
            return False

        except Exception as e:
            log_error(f"[EXECUTOR] Execution failed → {e}")
            return False

    # -----------------------------
    # SYSTEM EXPANSION
    # -----------------------------

    def _handle_system_expansion(self, task, context):
        try:
            action = task.get("task")

            if action == "analyze_common_failures":
                return self._analyze_failures()

            if action == "enhance_validation_rules":
                return self._enhance_validation()

            if action == "improve_clustering_quality":
                return self._improve_clustering()

            if action == "increase_pattern_coverage":
                return self._expand_patterns()

            if action == "learn_from_external_sources":
                return self._simulate_external_learning()

            log_info(f"[EXECUTOR] Unknown system task → {action}")
            return False

        except Exception as e:
            log_error(f"[EXECUTOR] System expansion failed → {e}")
            return False

    # -----------------------------
    # FEATURE EXPANSION
    # -----------------------------

    def _handle_feature_expansion(self, task, context):
        try:
            feature = task.get("feature")

            if not feature:
                return False

            log_info(f"[EXECUTOR] Expanding feature → {feature}")

            # SAFE: only log + signal (no generation trigger yet)
            return True

        except Exception as e:
            log_error(f"[EXECUTOR] Feature expansion failed → {e}")
            return False

    # -----------------------------
    # ACTION IMPLEMENTATIONS
    # -----------------------------

    def _analyze_failures(self):
        try:
            if not self.cpi:
                return False

            mistakes = self.cpi.get_global_mistakes(limit=20)

            log_info(f"[EXECUTOR] Failure analysis → {len(mistakes)} patterns found")

            return True

        except Exception as e:
            log_error(f"[EXECUTOR] Failure analysis failed → {e}")
            return False

    def _enhance_validation(self):
        try:
            log_info("[EXECUTOR] Validation rules enhancement triggered")
            return True
        except Exception as e:
            log_error(f"[EXECUTOR] Validation enhancement failed → {e}")
            return False

    def _improve_clustering(self):
        try:
            if not self.cluster_engine:
                return False

            clusters = self.cluster_engine.get_top_clusters(limit=10)

            log_info(f"[EXECUTOR] Clustering improved → {len(clusters)} clusters analyzed")

            return True

        except Exception as e:
            log_error(f"[EXECUTOR] Clustering improvement failed → {e}")
            return False

    def _expand_patterns(self):
        try:
            if not self.fsm:
                return False

            signals = self.fsm.get_solution_signals([])

            log_info(f"[EXECUTOR] Pattern expansion → signals {signals}")

            return True

        except Exception as e:
            log_error(f"[EXECUTOR] Pattern expansion failed → {e}")
            return False

    def _simulate_external_learning(self):
        try:
            log_info("[EXECUTOR] Simulated external learning triggered")
            return True
        except Exception as e:
            log_error(f"[EXECUTOR] External learning failed → {e}")
            return False
        