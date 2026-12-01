import threading

from core.functions.logging.logger import log_info, log_error

# NEW LAYERS
from ..pipeline.stage_manager import StageManager
from ..intelligence.query_analyzer import QueryAnalyzer
from ..intelligence.intent_tech_fusion import IntentTechFusion
from ..context.context_engine import ContextEngine
from ..v1.retrieval_controller import RetrievalController
from ..v2.output_validator import OutputValidator
from ..observability.metrics_tracker import MetricsTracker
from ..memory.cache_memory import CacheMemory
from ..pipeline.pipeline_config import PipelineConfig
from ..constants import DEFAULT_STRATEGY



class KnowledgeOrchestratorV3:
    """
    Stage 30 — True Knowledge Orchestrator

    Purpose:
    - control full pipeline execution
    - integrate intelligence + retrieval + enhancement + validation
    - provide structured, safe knowledge output
    """

    def __init__(self, base_orchestrator, enhancement_pipeline=None):
        """
        base_orchestrator = your existing v1 orchestrator (we reuse components)
        """

        self.base = base_orchestrator

        # ---------------------------
        # NEW CORE SYSTEMS
        # ---------------------------
        self.metrics = MetricsTracker()
        self.stage_manager = StageManager(metrics_tracker=self.metrics)
        self.pipeline_config = PipelineConfig()

        self.query_analyzer = QueryAnalyzer()
        self.fusion = IntentTechFusion()

        self.context_engine = ContextEngine()
        self.output_validator = OutputValidator()

        # ---------------------------
        # REUSE EXISTING COMPONENTS
        # ---------------------------
        self.query_rewriter = getattr(self.base, "query_rewriter", None)
        self.source_selector = getattr(self.base, "source_selector", None)
        self.retriever = getattr(self.base, "retriever", None)
        self.ranking_engine = getattr(self.base, "ranking_engine", None)
        self.enhancement_pipeline = enhancement_pipeline if enhancement_pipeline else getattr(self.base, "enhancement_pipeline", None)

        self.knowledge_memory = self.base.knowledge_memory
        self.cache = CacheMemory()

        # new abstraction
        self.retrieval_controller = RetrievalController(
            retriever=self.retriever,
            knowledge_memory=self.knowledge_memory
        )
        # ---------------------------
        # OPTIONAL: NON-BLOCKING LEARNING (NO LOOP)
        # ---------------------------
        self.builder = getattr(self.base, "builder", None) if hasattr(self.base, "builder") else None
        self.failure_memory = getattr(self.base, "failure_memory", None) if hasattr(self.base, "failure_memory") else None


    # --------------------------------------------------
    # MAIN ENTRY
    # --------------------------------------------------

    def run(self, user_prompt, project_context="", request_id=None):
        try:
            if not isinstance(user_prompt, str):
                user_prompt = str(user_prompt or "")
                
            # ---------------------------
            # CACHE CHECK (FAST PATH)
            # ---------------------------
            cached = None
            if self.cache:
                try:
                    cached = self.cache.get(user_prompt)
                except Exception:
                    cached = None

            if cached:
                try:
                    self.metrics.start_pipeline(request_id)
                    self.metrics.add_metric("cache_hit", True)
                    self.metrics.end_pipeline()
                except Exception:
                    pass
                return cached

            # ---------------------------
            # PIPELINE START
            # ---------------------------
            self.metrics.start_pipeline(request_id)

            # ---------------------------
            # 1. QUERY ANALYSIS
            # ---------------------------
            analysis = self.stage_manager.run_stage(
                "query_analysis",
                self.query_analyzer.run,
                query=user_prompt
            ) or {}

            # ---------------------------
            # 2. BASE DETECTION (reuse v1)
            # ---------------------------
            techs = self.base.tech_classifier.run(user_prompt)
            intent = self.base.intent_detector.run(user_prompt)

            # ---------------------------
            # 3. FUSION
            # ---------------------------
            fused = self.stage_manager.run_stage(
                "fusion",
                self.fusion.run,
                analysis=analysis,
                techs=techs,
                intent=intent
            ) or {}

            techs = fused.get("techs", techs)
            intent = fused.get("intent", intent)
            
            # ---------------------------
            # NORMALIZE TECHS (CRITICAL FIX)
            # ---------------------------
            if not isinstance(techs, (list, tuple)):
                if techs:
                    techs = [techs]
                else:
                    techs = []
        
            strategy = fused.get("strategy", DEFAULT_STRATEGY)
            pipeline_stages = self.pipeline_config.get_pipeline(strategy)

            log_info(f"[ORCH_V3] intent={intent} techs={techs} strategy={strategy}", request_id=request_id)
            
            # ---------------------------
            # DYNAMIC PIPELINE EXECUTION (SINGLE LOOP)
            # ---------------------------
            results = {
                "chunks": [],
                "ranked": [],
                "context": "",
                "final": ""
            }

            for stage in pipeline_stages:
                
                # ---------------------------
                # SKIP ALREADY EXECUTED STAGES
                # ---------------------------
                if stage == "query_analysis":
                    continue

                elif stage == "fusion":
                    continue

                # ---------------------------
                # QUERY REWRITE
                # ---------------------------
                if stage == "query_rewrite":
                    if self.query_rewriter and hasattr(self.query_rewriter, "run"):
                        results["refined_query"] = self.stage_manager.run_stage(
                            stage,
                            self.query_rewriter.run,
                            user_prompt=user_prompt,
                            techs=techs,
                            intent=intent,
                            project_context=project_context
                        ) or user_prompt
                    else:
                        results["refined_query"] = user_prompt

                # ---------------------------
                # SOURCE SELECTION
                # ---------------------------
                elif stage == "source_selection":
                    if self.source_selector and hasattr(self.source_selector, "run"):
                        results["sources"] = self.stage_manager.run_stage(
                            stage,
                            self.source_selector.run,
                            techs=techs,
                            intent=intent
                        ) or []
                    else:
                        results["sources"] = []

                # ---------------------------
                # RETRIEVAL
                # ---------------------------
                elif stage == "retrieval":
                    results["chunks"] = self.stage_manager.run_stage(
                        stage,
                        self.retrieval_controller.run,
                        query=results.get("refined_query", user_prompt),
                        techs=techs,
                        sources=results.get("sources", [])
                    ) or []

                    if not results["chunks"]:
                        # FAILURE TRACK
                        if self.failure_memory:
                            try:
                                self.failure_memory.store(user_prompt, techs, intent)
                            except Exception:
                                pass

                        # ASYNC LEARNING (UNCHANGED)
                        if self.builder and isinstance(techs, (list, tuple)) and techs:
                            try:
                                urls = []
                                
                                if hasattr(self.base, "get_learning_sources"):
                                    result_urls = self.base.get_learning_sources(user_prompt, techs, intent)

                                    if isinstance(result_urls, tuple) and len(result_urls) == 2:
                                        _, urls = result_urls
                                        if not isinstance(urls, (list, tuple)):
                                            urls = []
                                    else:
                                        urls = []
                                if isinstance(urls, (list, tuple)) and urls:
                                    for tech in techs:
                                        try:
                                            threading.Thread(
                                                target=self.builder.build_from_urls,
                                                args=(tech, urls),
                                                daemon=True
                                            ).start()
                                        except Exception:
                                            continue
                            except Exception:
                                pass

                        try:
                            self.metrics.mark_failure()
                            self.metrics.end_pipeline()
                        except Exception:
                            pass
                        return ""

                # ---------------------------
                # ENHANCEMENT
                # ---------------------------
                elif stage == "enhancement":
                    if self.enhancement_pipeline:
                        enhanced_chunks = self.stage_manager.run_stage(
                            stage,
                            self.enhancement_pipeline.run,
                            query=results.get("refined_query", user_prompt),
                            chunks=results.get("chunks", []),
                            techs=techs,
                            intent=intent
                        )

                        # ONLY overwrite if valid
                        if isinstance(enhanced_chunks, (list, tuple)) and enhanced_chunks:
                            results["chunks"] = enhanced_chunks

                    # ---------------------------
                    # FEEDBACK ADAPTATION (v2 reuse)
                    # ---------------------------
                    if hasattr(self.base, "feedback_memory") and self.base.feedback_memory:
                        try:
                            feedback_entries = self.base.feedback_memory.get_all()
                            if feedback_entries and results.get("chunks"):
                                from ..v2.feedback_adapter import FeedbackAdapter
                                adapter = FeedbackAdapter()

                                results["chunks"] = adapter.run(
                                    results.get("chunks", []),
                                    feedback_entries
                                )
                        except Exception:
                            pass

                # ---------------------------
                # RANKING
                # ---------------------------
                elif stage == "ranking":
                    if self.ranking_engine and hasattr(self.ranking_engine, "run"):
                        results["ranked"] = self.stage_manager.run_stage(
                            stage,
                            self.ranking_engine.run,
                            query=results.get("refined_query", user_prompt),
                            chunks=results.get("chunks", [])
                        ) or []
                    else:
                        results["ranked"] = results.get("chunks", [])

                # ---------------------------
                # CONTEXT ENGINE
                # ---------------------------
                elif stage == "context_engine":
                    results["context"] = self.stage_manager.run_stage(
                        stage,
                        self.context_engine.run,
                        chunks=results.get("ranked", []),
                        intent=intent,
                        analysis=analysis
                    ) or ""

                # ---------------------------
                # OUTPUT VALIDATION
                # ---------------------------
                elif stage == "output_validation":
                    results["final"] = self.stage_manager.run_stage(
                        stage,
                        self.output_validator.run,
                        context=results.get("context", "")
                    ) or ""
                    
                else:
                    # unknown stage (safe ignore + log)
                    try:
                        log_info(f"[ORCH_V3] Skipping unknown stage: {stage}")
                    except Exception:
                        pass

            # ---------------------------
            # PIPELINE END
            # ---------------------------
            self.metrics.end_pipeline()

            final_output = results.get("final")

            if not final_output:
                raw = results.get("context", "")
                final_output = self.output_validator.run(raw) if raw else ""

            # ---------------------------
            # CACHE STORE
            # ---------------------------
            if final_output and self.cache:
                try:
                    self.cache.store(user_prompt, final_output)
                except Exception:
                    pass

            return final_output

        except Exception as e:
            log_error(f"[ORCH_V3] Failed → {e}", request_id=request_id)

            try:
                self.metrics.mark_failure()
                self.metrics.end_pipeline()
            except Exception:
                pass

            return ""