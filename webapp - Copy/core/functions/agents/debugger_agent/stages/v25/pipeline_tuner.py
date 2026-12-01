from core.functions.logging.logger import log_error


class PipelineTuner:

    def tune(self, signals):
        try:
            if not isinstance(signals, dict):
                return {}

            config = {}

            config.update(self._tune_exploration(signals))
            config.update(self._tune_fix_limits(signals))
            config.update(self._tune_confidence_threshold(signals))
            config.update(self._tune_strategy_bias(signals))

            return config

        except Exception as e:
            log_error(f"[STAGE25] Pipeline tuning failed → {e}")
            return {}

    def _tune_exploration(self, signals):
        result = {}

        try:
            success_rate = signals.get("success_rate", 0)

            try:
                success_rate = float(success_rate)
                success_rate = max(0.0, min(1.0, success_rate))
            except Exception:
                success_rate = 0.0

            if success_rate < 0.3:
                result["exploration_boost"] = True
            elif success_rate > 0.8:
                result["exploration_boost"] = False

        except Exception:
            pass

        return result

    def _tune_fix_limits(self, signals):
        result = {}

        try:
            error_count = signals.get("error_count", 0)

            if error_count > 20:
                result["top_k"] = 3
            elif error_count < 5:
                result["top_k"] = 7

        except Exception:
            pass

        return result

    def _tune_confidence_threshold(self, signals):
        result = {}

        try:
            avg_conf = signals.get("avg_confidence", 50)

            if isinstance(avg_conf, (int, float)) and avg_conf <= 1:
                avg_conf = avg_conf * 100

            if avg_conf < 40:
                result["min_confidence"] = 50
            elif avg_conf > 80:
                result["min_confidence"] = 70

        except Exception:
            pass

        return result

    def _tune_strategy_bias(self, signals):
        result = {}

        try:
            fix_count = signals.get("fix_count", 0)
            error_count = signals.get("error_count", 0)

            if fix_count == 0 and error_count > 0:
                result["strategy"] = "explore"
            elif fix_count > 0 and error_count == 0:
                result["strategy"] = "stabilize"

        except Exception:
            pass

        return result