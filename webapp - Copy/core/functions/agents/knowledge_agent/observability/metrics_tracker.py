from time import time
from core.functions.logging.logger import log_info


class MetricsTracker:
    """
    Stage 30 — Observability / Metrics Tracker

    Purpose:
    - track pipeline execution metrics
    - measure stage latency
    - detect bottlenecks
    - support future:
        • adaptive orchestration
        • performance tuning
        • failure diagnostics

    Rules:
    - lightweight
    - no external systems
    - no blocking operations
    """

    MAX_HISTORY = 200

    def __init__(self):
        self._current = {}
        self._history = []

    # --------------------------------------------------
    # PIPELINE START / END
    # --------------------------------------------------

    def start_pipeline(self, request_id=None):
        self._current = {
            "request_id": request_id,
            "start_time": time(),
            "stages": {},
            "success": True,
        }

    def end_pipeline(self):
        if not self._current:
            return

        self._current["end_time"] = time()
        self._current["total_time"] = round(
            self._current["end_time"] - self._current["start_time"], 4
        )

        # store history
        if len(self._history) >= self.MAX_HISTORY:
            self._history.pop(0)

        self._history.append(self._current)

        try:
            log_info(f"[METRICS] total_time={self._current['total_time']}s")
        except Exception:
            pass

        self._current = {}

    # --------------------------------------------------
    # STAGE TRACKING
    # --------------------------------------------------

    def start_stage(self, stage_name):
        if not self._current:
            return

        self._current["stages"].setdefault(stage_name, []).append({
            "start": time(),
            "end": None,
            "duration": None,
        })

    def end_stage(self, stage_name):
        if not self._current:
            return

        stages = self._current["stages"].get(stage_name)
        if not stages or not isinstance(stages, list):
            return

        stage = stages[-1]

        if not isinstance(stage, dict) or "start" not in stage:
            return

        stage["end"] = time()
        stage["duration"] = round(stage["end"] - stage["start"], 4)

        try:
            log_info(f"[STAGE] {stage_name}={stage['duration']}s")
        except Exception:
            pass

    # --------------------------------------------------
    # FAILURE TRACKING
    # --------------------------------------------------

    def mark_failure(self):
        if not self._current:
            return

        self._current["success"] = False

    # --------------------------------------------------
    # CUSTOM METRICS
    # --------------------------------------------------

    def add_metric(self, key, value):
        if not self._current:
            return

        self._current[key] = value

    # --------------------------------------------------
    # ACCESSORS
    # --------------------------------------------------

    def get_last(self):
        if not self._history:
            return {}
        return self._history[-1]

    def get_all(self):
        return list(self._history)