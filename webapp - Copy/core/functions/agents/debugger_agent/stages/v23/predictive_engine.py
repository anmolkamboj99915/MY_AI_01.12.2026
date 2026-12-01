from core.functions.logging.logger import log_error


class PredictiveEngine:
    """
    Stage-23: Predictive Engine

    Predicts which fixes are more likely to succeed based on:
    - past error embeddings (Stage 22)
    - fix success history (Stage 22)
    - pattern relationships (Stage 22)

    This does NOT override ranking — it only adds a prediction signal.
    """

    def __init__(self, error_index=None, fix_tracker=None, pattern_graph=None):
        self.error_index = error_index
        self.fix_tracker = fix_tracker
        self.pattern_graph = pattern_graph

    def score(self, errors, fixes):
        """
        Attach prediction score to fixes
        """
        try:
            if not fixes or not isinstance(fixes, list):
                return fixes

            predictions = []

            for f in fixes:
                try:
                    if not isinstance(f, dict):
                        continue

                    score = 0.0

                    # -------------------------------
                    # 1. Similar past error matches
                    # -------------------------------
                    if self.error_index and errors:
                        try:
                            matches = self.error_index.search(errors[0], top_k=3)
                            if matches:
                                score += 0.3
                        except Exception:
                            pass

                    # -------------------------------
                    # 2. Fix success history
                    # -------------------------------
                    if self.fix_tracker:
                        try:
                            success_rate = self.fix_tracker.get_score(f)
                            if success_rate is not None:
                                score += 0.4 * success_rate
                        except Exception:
                            pass

                    # -------------------------------
                    # 3. Pattern relationships
                    # -------------------------------
                    if self.pattern_graph:
                        try:
                            relation_score = self.pattern_graph.score(f)
                            if relation_score:
                                score += 0.3 * relation_score
                        except Exception:
                            pass

                    # clamp
                    score = max(0.0, min(1.0, score))

                    new_f = dict(f)
                    new_f["prediction_score"] = score
                    predictions.append(new_f)

                except Exception:
                    continue

            return predictions

        except Exception as e:
            log_error(f"[PREDICTIVE_ENGINE] scoring failed → {e}")
            return fixes

    def adjust_confidence(self, fixes):
        """
        Blend prediction score into confidence (SAFE adjustment)
        """
        try:
            if not fixes or not isinstance(fixes, list):
                return fixes

            adjusted = []

            for f in fixes:
                try:
                    if not isinstance(f, dict):
                        continue

                    new_f = dict(f)

                    pred = new_f.get("prediction_score")
                    if pred is None:
                        adjusted.append(new_f)
                        continue

                    base_conf = new_f.get("confidence", 50)

                    adjusted_conf = base_conf * (0.8 + 0.4 * pred)

                    new_f["confidence"] = max(0, min(100, adjusted_conf))

                    adjusted.append(new_f)

                except Exception:
                    continue

            adjusted.sort(key=lambda x: x.get("confidence", 0), reverse=True)

            return adjusted

        except Exception as e:
            log_error(f"[PREDICTIVE_ENGINE] adjust failed → {e}")
            return fixes