from core.functions.logging.logger import log_info, log_error

# ---------------------------
# V1 COMPONENTS ONLY
# ---------------------------
from .v1.orchestrator import KnowledgeOrchestrator
from .v1.tech_classifier import TechClassifier
from .v1.intent_detector import IntentDetector
from .v1.query_rewriter import QueryRewriter
from .v1.source_selector import SourceSelector
from .v1.multi_source_retriever import MultiSourceRetriever
from .v1.ranking_engine import RankingEngine
from .v1.context_builder import ContextBuilder
from .v1.confidence_scorer import ConfidenceScorer
from .memory.feedback_memory import FeedbackMemory
from .v2.enhancement_pipeline import EnhancementPipeline
from .v3.knowledge_orchestrator_v3 import KnowledgeOrchestratorV3


# ---------------------------
# MEMORY
# ---------------------------
from .memory.knowledge_memory import KnowledgeMemory
from .memory.failure_memory import FailureMemory


class KnowledgeAgent:
    """
    KnowledgeAgent — SINGLE LOOP SYSTEM

    - v3 orchestrator (primary controller)
    - v1 components reused (no direct execution)
    - NO fallback
    - NO parallel pipelines
    """

    def __init__(self):
        try:
            self.feedback_memory = FeedbackMemory()
            base_orchestrator = KnowledgeOrchestrator(
                tech_classifier=TechClassifier(),
                intent_detector=IntentDetector(),
                query_rewriter=QueryRewriter(),
                source_selector=SourceSelector(),
                retriever=MultiSourceRetriever(),
                ranking_engine=RankingEngine(),
                context_builder=ContextBuilder(),
                confidence_scorer=ConfidenceScorer(),
                knowledge_memory=KnowledgeMemory(),
                failure_memory=FailureMemory(),
                feedback_memory=self.feedback_memory,
            )
            
            # ---------------------------
            # ENHANCEMENT PIPELINE (v2)
            # ---------------------------
            enhancement_pipeline = EnhancementPipeline()

            # ---------------------------
            # FINAL ORCHESTRATOR (v3)
            # ---------------------------
            self.orchestrator = KnowledgeOrchestratorV3(
                base_orchestrator=base_orchestrator,
                enhancement_pipeline=enhancement_pipeline
            )

            log_info("[KNOWLEDGE_AGENT] Initialized (Stage 30 - v3 active)")
            
            # ---------------------------
            # VALIDATE ENHANCEMENT PIPELINE (v2)
            # ---------------------------
            try:
                if getattr(self.orchestrator, "enhancement_pipeline", None):
                    log_info("[KNOWLEDGE_AGENT] v2 enhancement pipeline active")
                else:
                    log_error("[KNOWLEDGE_AGENT] v2 enhancement pipeline missing")
            except Exception:
                log_error("[KNOWLEDGE_AGENT] v2 pipeline validation failed")


        except Exception as e:
            log_error(f"[KNOWLEDGE_AGENT] Init failed → {e}")
            self.orchestrator = None

    def get_relevant_knowledge(self, user_prompt, request_id=None, project_context=""):
        """
        SINGLE ENTRY → SINGLE FLOW
        """

        try:
            if not self.orchestrator:
                return ""

            return self.orchestrator.run(
                user_prompt=user_prompt,
                project_context=project_context,
                request_id=request_id
            )

        except Exception as e:
            log_error(f"[KNOWLEDGE_AGENT] Failed → {e}", request_id=request_id)
            return ""


__all__ = ["KnowledgeAgent"]