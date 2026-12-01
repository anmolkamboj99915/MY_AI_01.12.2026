from .error_guard import ErrorGuard


class StageManager:
    """
    Stage 30 — Pipeline Execution Controller

    Purpose:
    - control execution of pipeline stages
    - provide safe execution wrapper
    - allow future:
        • dynamic stage skipping
        • adaptive pipelines
        • metrics integration

    Rules:
    - NO business logic
    - NO data transformation
    - ONLY execution control
    """

    def __init__(self, metrics_tracker=None):
        self.metrics = metrics_tracker
        self.error_guard = ErrorGuard()

    # --------------------------------------------------
    # MAIN EXECUTION
    # --------------------------------------------------

    def run_stage(self, stage_name, fn, **kwargs):
        """
        Execute a stage safely

        :param stage_name: str
        :param fn: callable
        :param kwargs: function arguments
        :return: result or None
        """

        if not callable(fn):
            if self.metrics:
                try:
                    self.metrics.mark_failure()
                except Exception:
                    pass
            return None

        # ---------------------------
        # METRICS START
        # ---------------------------
        if self.metrics:
            try:
                self.metrics.start_stage(stage_name)
            except Exception:
                pass

        try:
            result = fn(**kwargs)

            # ---------------------------
            # METRICS END
            # ---------------------------
            if self.metrics:
                try:
                    self.metrics.end_stage(stage_name)
                except Exception:
                    pass

            return result

        except Exception as e:
            result = None

            if self.error_guard:
                result = self.error_guard.handle(stage_name, e, default=None)

            if self.metrics:
                try:
                    self.metrics.mark_failure()
                    self.metrics.end_stage(stage_name) 
                except Exception:
                    pass

            return result

    # --------------------------------------------------
    # CONDITIONAL EXECUTION
    # --------------------------------------------------

    def run_if(self, condition, stage_name, fn, **kwargs):
        """
        Execute stage only if condition is True
        """

        if not condition:
            return None

        return self.run_stage(stage_name, fn, **kwargs)

    # --------------------------------------------------
    # BATCH EXECUTION (SEQUENTIAL)
    # --------------------------------------------------

    def run_pipeline(self, stages):
        """
        Run multiple stages in order

        stages = [
            ("stage1", fn1, {kwargs}),
            ("stage2", fn2, {kwargs}),
        ]
        """

        results = {}

        for stage_name, fn, kwargs in stages:
            result = self.run_stage(stage_name, fn, **(kwargs or {}))
            results[stage_name] = result

        return results