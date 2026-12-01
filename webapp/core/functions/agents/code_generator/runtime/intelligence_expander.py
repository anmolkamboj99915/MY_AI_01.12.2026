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


class IntelligenceExpander:
    """
    Stage-9: Autonomous Intelligence Expander

    PURPOSE:
    - Decide what system should improve next
    - Generate expansion tasks
    - Guide autonomous evolution

    DESIGN:
    - Signal-based (no randomness)
    - Safe (never breaks system)
    - Lightweight (no heavy compute)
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

    # -----------------------------
    # HELPERS
    # -----------------------------

    def _safe_dict(self, data):
        return data if isinstance(data, dict) else {}

    def _safe_list(self, data):
        if isinstance(data, (list, tuple, set)):
            return list(data)
        return []

    # -----------------------------
    # CORE DECISION ENGINE
    # -----------------------------

    def analyze_system_state(self, features=None):
        """
        Analyze intelligence state of system
        """
        try:
            features = self._safe_list(features)

            signals = {
                "has_patterns": False,
                "has_solutions": False,
                "risk_detected": False,
                "cluster_strength": 0
            }

            if self.cpi:
                intel = self._safe_dict(self.cpi.get_intelligence_signals(features))
                signals["has_patterns"] = intel.get("has_strong_patterns", False)
                signals["risk_detected"] = intel.get("risk_detected", False)

            if self.fsm:
                sol = self._safe_dict(self.fsm.get_solution_signals(features))
                signals["has_solutions"] = sol.get("strong_match", False)

            if self.cluster_engine:
                clusters = [
                    c for c in self._safe_list(self.cluster_engine.get_top_clusters(limit=3))
                    if isinstance(c, dict)
                ]
                signals["cluster_strength"] = len(clusters)

            return signals

        except Exception as e:
            log_error(f"[EXPANDER] State analysis failed → {e}")
            return {}

    # -----------------------------
    # EXPANSION STRATEGY
    # -----------------------------

    def decide_expansion(self, features=None):
        """
        Decide what kind of expansion is needed
        """
        try:
            signals = self.analyze_system_state(features)

            decision = {
                "expand": False,
                "type": None,
                "reason": None,
                "priority": "low"
            }

            # -----------------------------
            # RISK → FIX SYSTEM
            # -----------------------------
            if signals.get("risk_detected"):
                decision.update({
                    "expand": True,
                    "type": "stability_improvement",
                    "reason": "Global mistakes detected",
                    "priority": "high"
                })
                return decision

            # -----------------------------
            # NO SOLUTIONS → LEARN MORE
            # -----------------------------
            if not signals.get("has_solutions"):
                decision.update({
                    "expand": True,
                    "type": "knowledge_expansion",
                    "reason": "Lack of reusable solutions",
                    "priority": "medium"
                })
                return decision

            # -----------------------------
            # WEAK CLUSTERS → IMPROVE LEARNING
            # -----------------------------
            if signals.get("cluster_strength", 0) < 2:
                decision.update({
                    "expand": True,
                    "type": "pattern_strengthening",
                    "reason": "Weak pattern clustering",
                    "priority": "medium"
                })
                return decision

            # -----------------------------
            # STRONG SYSTEM → FEATURE EXPANSION
            # -----------------------------
            if signals.get("has_patterns") and signals.get("has_solutions"):
                decision.update({
                    "expand": True,
                    "type": "feature_expansion",
                    "reason": "System ready for growth",
                    "priority": "low"
                })
                return decision

            return decision

        except Exception as e:
            log_error(f"[EXPANDER] Expansion decision failed → {e}")
            return {
                "expand": False,
                "type": None,
                "reason": "error",
                "priority": "low"
            }

    # -----------------------------
    # TASK GENERATION
    # -----------------------------

    def generate_expansion_tasks(self, features=None):
        """
        Convert expansion decision into actionable tasks
        """
        try:
            decision = self.decide_expansion(features)

            if not decision.get("expand"):
                return []

            etype = decision.get("type")

            tasks = []

            # -----------------------------
            # STABILITY TASKS
            # -----------------------------
            if etype == "stability_improvement":
                tasks.append({
                    "task": "analyze_common_failures",
                    "description": "Identify and fix recurring system issues",
                    "priority": "high"
                })

                tasks.append({
                    "task": "enhance_validation_rules",
                    "description": "Improve validation to prevent known errors",
                    "priority": "high"
                })

            # -----------------------------
            # KNOWLEDGE EXPANSION
            # -----------------------------
            elif etype == "knowledge_expansion":
                tasks.append({
                    "task": "learn_from_external_sources",
                    "description": "Fetch new patterns from external repositories",
                    "priority": "medium"
                })

                tasks.append({
                    "task": "increase_pattern_coverage",
                    "description": "Expand known solution space",
                    "priority": "medium"
                })

            # -----------------------------
            # PATTERN STRENGTHENING
            # -----------------------------
            elif etype == "pattern_strengthening":
                tasks.append({
                    "task": "improve_clustering_quality",
                    "description": "Refine pattern grouping",
                    "priority": "medium"
                })

            # -----------------------------
            # FEATURE EXPANSION
            # -----------------------------
            elif etype == "feature_expansion":
                tasks.append({
                    "task": "discover_new_features",
                    "description": "Identify new capabilities to build",
                    "priority": "low"
                })

                tasks.append({
                    "task": "expand_existing_features",
                    "description": "Enhance current feature set",
                    "priority": "low"
                })

            log_info(f"[EXPANDER] Generated {len(tasks)} expansion tasks")

            return tasks

        except Exception as e:
            log_error(f"[EXPANDER] Task generation failed → {e}")
            return []