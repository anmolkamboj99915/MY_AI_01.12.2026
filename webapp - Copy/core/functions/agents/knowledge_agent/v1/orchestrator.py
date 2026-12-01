import os
from core.functions.logging.logger import log_error
from core.functions.research.knowledge_builder import KnowledgeBuilder


class KnowledgeOrchestrator:
    """
    Stage 30 — Component Container (v1)

    Purpose:
    - provide reusable components to v3 orchestrator
    - NO execution logic
    - NO pipeline control
    """

    def __init__(
        self,
        tech_classifier,
        intent_detector,
        query_rewriter,
        source_selector,
        retriever,
        ranking_engine,
        context_builder,
        confidence_scorer=None,
        knowledge_memory=None,
        failure_memory=None,
        feedback_memory=None,
        enhancement_pipeline=None,
    ):
        self.tech_classifier = tech_classifier
        self.intent_detector = intent_detector
        self.query_rewriter = query_rewriter
        self.source_selector = source_selector
        self.retriever = retriever
        self.ranking_engine = ranking_engine
        self.context_builder = context_builder
        self.confidence_scorer = confidence_scorer
        self.knowledge_memory = knowledge_memory
        self.failure_memory = failure_memory
        self.feedback_memory = feedback_memory
        self.enhancement_pipeline = enhancement_pipeline
        if self.enhancement_pipeline is None:
            log_error("[KNOWLEDGE_ORCH] enhancement_pipeline not provided")
        self.feedback_adapter = None        
        self.builder = None
        try:
            self.builder = KnowledgeBuilder()
        except Exception as e:
            log_error(f"[KNOWLEDGE_ORCH] Builder init failed → {e}")
            self.builder = None
            
    def _get_learning_sources(self):
        """
        Dynamic loader:
        - reads local paths + URLs from config file
        - no hardcoding
        """

        base_dir = os.path.dirname(os.path.abspath(__file__))

        config_path = os.path.join(
            os.path.normpath(os.path.join(base_dir, "..")),
            "knowledge_file_paths",
            "file_paths_and_folder_paths.txt"
        )

        paths = []
        urls = []

        try:
            if not os.path.exists(config_path):
                return paths, urls

            with open(config_path, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()

                    if not line or line.startswith("#"):
                        continue

                    if line.startswith("PATH:"):
                        p = line.replace("PATH:", "").strip()
                        if p:
                            paths.append(p)

                    elif line.startswith("URL:"):
                        u = line.replace("URL:", "").strip()
                        if u:
                            urls.append(u)

        except Exception as e:
            log_error(f"[KNOWLEDGE_ORCH] learning sources load failed → {e}")

        return paths, urls

    def run(self, *args, **kwargs):
        """
        DISABLED IN STAGE 30

        v1 orchestrator is now ONLY a dependency container.
        Execution is fully controlled by v3.
        """
        raise RuntimeError("KnowledgeOrchestrator.run() is disabled. Use KnowledgeOrchestratorV3.")

    
    def get_learning_sources(self):
        return self._get_learning_sources()