from core.functions.logging.logger import log_info, log_error

from .quality_scorer import QualityScorer
from .prompt_evolution import PromptEvolution
from .decision_engine import DecisionEngine
from .self_modifier import SelfModifier

try:
    from ..memory.learning_graph import LearningGraph
except Exception:
    LearningGraph = None


class EvolutionOrchestrator:
    """
    Stage-5 Evolution Orchestrator

    Connects:
    - QualityScorer
    - PromptEvolution
    - DecisionEngine
    - SelfModifier
    - LearningGraph (if available)

    This is the central intelligence loop after generation.
    """

    def __init__(self):
        self.scorer = QualityScorer()
        self.prompt_evolver = PromptEvolution()
        self.decision_engine = DecisionEngine()
        self.self_modifier = SelfModifier()
        self.learning_graph = LearningGraph() if LearningGraph else None

    # ---------------------------
    # SAFETY HELPERS
    # ---------------------------

    def _safe_dict(self, data):
        return data if isinstance(data, dict) else {}

    def _safe_str(self, value):
        try:
            return str(value or "")
        except Exception:
            return ""

    # ---------------------------
    # MAIN PIPELINE
    # ---------------------------

    def process(
        self,
        code,
        prompt,
        feedback=None,
        context=None
    ):
        """
        Full evolution pipeline

        Returns:
        {
            "code": str,
            "prompt": str,
            "score": int,
            "decision": dict
        }
        """

        try:
            code = self._safe_str(code)
            prompt = self._safe_str(prompt)
            feedback = self._safe_dict(feedback)
            context = self._safe_dict(context)

            # ---------------------------
            # STEP 1: SCORE
            # ---------------------------
            score_data = self.scorer.score(code, feedback)
            if not isinstance(score_data, dict):
                score_data = {}

            # ---------------------------
            # STEP 2: DECISION
            # ---------------------------
            decision = self.decision_engine.decide(score_data, feedback)
            if not isinstance(decision, dict):
                decision = {}

            # ---------------------------
            # STEP 3: LEARNING GRAPH UPDATE
            # ---------------------------
            if self.learning_graph:
                try:
                    self.learning_graph.record(
                        code=code,
                        score=score_data.get("score"),
                        feedback=feedback,
                        context=context
                    )
                except Exception as e:
                    log_error(f"[EVOLUTION] Learning graph failed → {e}")

            # ---------------------------
            # STEP 4: PROMPT EVOLUTION
            # ---------------------------
            evolved_prompt = self.prompt_evolver.process(
                prompt=prompt,
                score=score_data.get("score"),
                feedback=feedback
            )

            # ---------------------------
            # STEP 5: SELF MODIFICATION
            # ---------------------------
            final_prompt = self.self_modifier.process(
                code=code,
                score_data=score_data,
                feedback=feedback,
                prompt=evolved_prompt
            )

            log_info(
                f"[EVOLUTION] Completed → score={score_data.get('score')} action={decision.get('action')}"
            )

            return {
                "code": code,
                "prompt": final_prompt,
                "score": score_data.get("score"),
                "decision": decision,
                "signals": score_data["signals"] if isinstance(score_data.get("signals"), dict) else {}
            }

        except Exception as e:
            log_error(f"[EVOLUTION] Process failed → {e}")
            return {
                "code": code,
                "prompt": prompt,
                "score": 0,
                "decision": {
                    "action": "fallback",
                    "retry": True
                },
                "signals": {}
            }

    # ---------------------------
    # QUICK HELPERS
    # ---------------------------

    def should_retry(self, result):
        try:
            if not isinstance(result, dict):
                return True

            decision = self._safe_dict(result.get("decision"))
            return decision.get("retry") is True
        except Exception:
            return True

    def should_expand(self, result):
        try:
            if not isinstance(result, dict):
                return False

            decision = self._safe_dict(result.get("decision"))
            return decision.get("expand_project") is True
        except Exception:
            return False

    def should_refactor(self, result):
        try:
            if not isinstance(result, dict):
                return False

            decision = self._safe_dict(result.get("decision"))
            return decision.get("refactor") is True
        except Exception:
            return False

    def get_confidence(self, result):
        try:
            if not isinstance(result, dict):
                return 0.0

            decision = self._safe_dict(result.get("decision"))
            return float(decision.get("confidence", 0.0))
        except Exception:
            return 0.0