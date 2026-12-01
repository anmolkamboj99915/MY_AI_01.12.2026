from core.functions.logging.logger import log_info


class PipelineConfig:
    """
    Stage 30 — Central Pipeline Configuration

    Purpose:
    - define execution order
    - allow dynamic pipeline control
    - support strategy-based execution

    NO logic here — only configuration
    """

    DEFAULT_PIPELINE = (
        "query_analysis",
        "fusion",
        "query_rewrite",
        "source_selection",
        "retrieval",
        "enhancement",
        "ranking",
        "context_engine",
        "output_validation",
    )

    STRATEGY_PIPELINES = {
        "direct": (
            "query_analysis",
            "fusion",
            "query_rewrite",
            "source_selection",
            "retrieval",
            "ranking",
            "context_engine",
            "output_validation",
        ),

        "exploratory": DEFAULT_PIPELINE,
        "deep": DEFAULT_PIPELINE,
    }

    def get_pipeline(self, strategy="exploratory"):
        try:
            strategy = str(strategy or "").strip().lower()
        except Exception:
            strategy = "exploratory"
        pipeline = self.STRATEGY_PIPELINES.get(strategy)

        if not isinstance(pipeline, (list, tuple)):
            pipeline = list(self.DEFAULT_PIPELINE)
        else:
            pipeline = list(pipeline)

        try:
            log_info(f"[PIPELINE_CONFIG] strategy={strategy} stages={pipeline}")
        except Exception:
            pass

        return pipeline