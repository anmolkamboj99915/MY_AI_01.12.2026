from core.functions.logging.logger import log_error


class FixerPipeline:
    """
    Thin wrapper around PipelineOrchestrator.
    """

    def __init__(self, orchestrator):
        self.orchestrator = orchestrator

    def run(self, **kwargs):
        request_id = kwargs.get("request_id")

        if not self.orchestrator:
            return {"fixed": [], "failed": ["missing_orchestrator"]}

        if not hasattr(self.orchestrator, "run") or not callable(getattr(self.orchestrator, "run", None)):
            return {"fixed": [], "failed": ["invalid_orchestrator"]}

        try:
            result = self.orchestrator.run(**kwargs)

            # 🔒 strict result validation
            if not isinstance(result, dict):
                return {
                    "fixed": [],
                    "failed": ["invalid_result"]
                }

            # 🔒 preserve original if needed
            original_fixed = result.get("fixed")
            original_failed = result.get("failed")

            # safe normalization (non-destructive)
            if isinstance(original_fixed, list):
                fixed = original_fixed
            elif original_fixed is None:
                fixed = []
            else:
                fixed = [original_fixed]

            if isinstance(original_failed, list):
                failed = original_failed
            elif original_failed is None:
                failed = []
            else:
                failed = [original_failed]

            result["fixed"] = fixed
            result["failed"] = failed

            return result

        except Exception as e:
            log_error(
                f"[FixerPipeline] Crash → {str(e)[:200]}",
                request_id=request_id
            )
            return {
                "fixed": [],
                "failed": ["pipeline_crash"]
            }