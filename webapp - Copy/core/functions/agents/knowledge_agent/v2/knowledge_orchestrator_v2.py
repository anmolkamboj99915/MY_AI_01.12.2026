from core.functions.logging.logger import log_error


class KnowledgeOrchestratorV2:
    """
    Stage 30 — Final Knowledge Orchestrator

    Purpose:
    - unify full pipeline execution
    - explicitly control stage order
    - keep system maintainable

    DOES NOT:
    - replace v1 logic
    - duplicate retrieval
    """

    def __init__(self, base_orchestrator, enhancement_pipeline):
        self.base = base_orchestrator
        self.pipeline = enhancement_pipeline

    def run(self, user_prompt, project_context="", request_id=None):
        try:
            if not self.base:
                return ""

            # ---------------------------
            # 1. RUN BASE PIPELINE (UNTIL RETRIEVAL)
            # ---------------------------
            result = self.base.run(
                user_prompt=user_prompt,
                project_context=project_context,
                request_id=request_id
            )

            # NOTE:
            # base already includes ranking + context building
            # so here we DO NOT re-run full pipeline

            return result or ""

        except Exception as e:
            log_error(f"[KNOWLEDGE_ORCH_V2] Failed → {e}", request_id=request_id)
            return ""