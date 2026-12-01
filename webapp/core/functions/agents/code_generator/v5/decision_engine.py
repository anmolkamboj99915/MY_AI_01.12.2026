from core.functions.logging.logger import log_info, log_error
try:
    from ..intelligence.cross_project_intelligence import CrossProjectIntelligence
except Exception:
    CrossProjectIntelligence = None

class DecisionEngine:
    """
    Stage-5 Decision Engine (Central Intelligence)

    Purpose:
    - Decide what to do after code generation
    - Use:
        - Quality score
        - Feedback (debugger/reviewer)
        - Learning signals

    Decisions:
    - retry generation
    - accept result
    - evolve prompt
    - trigger expansion
    - trigger refactor
    """

    def __init__(self):
        try:
            self.cpi = CrossProjectIntelligence() if CrossProjectIntelligence else None
        except Exception:
            self.cpi = None

    # ---------------------------
    # SAFETY HELPERS
    # ---------------------------

    def _safe_dict(self, data):
        return data if isinstance(data, dict) else {}

    def _safe_list(self, data):
        if isinstance(data, (list, tuple, set)):
            return list(data)
        return []

    def _safe_int(self, value):
        try:
            return int(value)
        except Exception:
            return 0

    # ---------------------------
    # MAIN DECISION FUNCTION
    # ---------------------------

    def decide(self, score_data=None, feedback=None):
        """
        Input:
            score_data = {
                "score": int,
                "signals": dict,
                "breakdown": dict
            }

            feedback = {
                "issues": [],
                "fixes": [],
                "improvements": [],
                "suggestions": []
            }

        Output:
            {
                "action": str,
                "retry": bool,
                "evolve_prompt": bool,
                "expand_project": bool,
                "refactor": bool,
                "confidence": float
            }
        """

        try:
            if not isinstance(score_data, dict):
                score_data = {}
            if not isinstance(feedback, dict):
                feedback = {}

            score = self._safe_int(score_data.get("score"))
            signals = self._safe_dict(score_data.get("signals"))
            score_data["signals"] = signals
            
            # 🔥 CROSS PROJECT INTELLIGENCE SIGNALS
            try:
                if self.cpi:
                    features = signals.get("features")
                    if not isinstance(features, (list, tuple, set)):
                        features = []

                    # fallback: try extracting from breakdown if available
                    if not features:
                        breakdown = self._safe_dict(score_data.get("breakdown"))
                        features = breakdown.get("features")
                        if not isinstance(features, (list, tuple, set)):
                            features = []

                    intelligence = self.cpi.get_intelligence_signals(list(features))

                    intelligence = intelligence if isinstance(intelligence, dict) else {}

                    signals["global_pattern_count"] = self._safe_int(intelligence.get("pattern_count"))
                    signals["global_mistake_count"] = self._safe_int(intelligence.get("mistake_count"))
                    signals["global_strength"] = bool(intelligence.get("has_strong_patterns"))
                    signals["global_risk"] = bool(intelligence.get("risk_detected"))
            except Exception as e:
                log_error(f"[DECISION] CPI signals failed → {e}")

            issues = self._safe_list(feedback.get("issues"))
            improvements = self._safe_list(feedback.get("improvements"))

            decision = {
                "action": "accept",
                "retry": False,
                "evolve_prompt": False,
                "expand_project": False,
                "refactor": False,
                "confidence": 0.5
            }
            
            # 🔥 GLOBAL RISK OVERRIDE
            if signals.get("global_risk") is True:
                decision = {
                    "action": "retry_due_to_risk",
                    "retry": True,
                    "evolve_prompt": True,
                    "expand_project": False,
                    "refactor": True,
                    "confidence": 0.3
                }

                log_info("[DECISION] Global risk detected → forcing retry")
                return decision

            # ---------------------------
            # CRITICAL FAILURE → RETRY
            # ---------------------------
            if signals.get("needs_retry") or score < 40:
                decision["action"] = "retry"
                decision["retry"] = True
                decision["evolve_prompt"] = True
                decision["confidence"] = 0.2

                log_info("[DECISION] Retry triggered (low score)")
                return decision

            # ---------------------------
            # MEDIUM QUALITY → IMPROVE
            # ---------------------------
            if 40 <= score < 70:
                decision["action"] = "improve"
                decision["retry"] = True
                decision["evolve_prompt"] = True
                decision["refactor"] = True
                decision["confidence"] = 0.5

                log_info("[DECISION] Improvement cycle triggered")
                return decision

            # ---------------------------
            # GOOD QUALITY → ACCEPT + LEARN
            # ---------------------------
            if 70 <= score < 85:
                decision["action"] = "accept_with_learning"
                decision["retry"] = False
                decision["evolve_prompt"] = True
                decision["confidence"] = 0.75

                # if improvements exist → refactor
                if improvements:
                    decision["refactor"] = True

                log_info("[DECISION] Accept with learning")
                return decision

            # ---------------------------
            # EXCELLENT → EXPAND SYSTEM
            # ---------------------------
            if score >= 85:
                decision["action"] = "expand"
                decision["retry"] = False
                decision["expand_project"] = True
                decision["evolve_prompt"] = False
                # 🔥 BOOST CONFIDENCE IF GLOBAL PATTERNS STRONG
                if signals.get("global_strength"):
                    decision["confidence"] = 0.99
                else:
                    decision["confidence"] = 0.95

                log_info("[DECISION] Expansion triggered (high quality)")
                return decision

            return decision

        except Exception as e:
            log_error(f"[DECISION] Decide failed → {e}")
            return {
                "action": "fallback",
                "retry": True,
                "evolve_prompt": False,
                "expand_project": False,
                "refactor": False,
                "confidence": 0.0
            }

    # ---------------------------
    # ADVANCED DECISION HELPERS
    # ---------------------------

    def should_store_learning(self, score_data):
        try:
            score = self._safe_int(score_data.get("score"))
            return score >= 70
        except Exception:
            return False

    def should_expand(self, score_data):
        try:
            score = self._safe_int(score_data.get("score"))
            return score >= 85
        except Exception:
            return False

    def should_retry(self, score_data):
        try:
            if not isinstance(score_data, dict):
                return True

            score = self._safe_int(score_data.get("score"))

            signals = score_data.get("signals")
            if not isinstance(signals, dict):
                signals = {}
                score_data["signals"] = signals

            return score < 50 or signals.get("needs_retry") is True
        except Exception:
            return True

    def get_priority(self, score_data):
        """
        Helps queue_manager / loops prioritize work
        """
        try:
            score = self._safe_int(score_data.get("score"))

            if score < 40:
                return "high"
            elif score < 70:
                return "medium"
            return "low"

        except Exception:
            return "medium"