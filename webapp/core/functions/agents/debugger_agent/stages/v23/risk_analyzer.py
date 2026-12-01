from core.functions.logging.logger import log_error


class RiskAnalyzer:
    """
    Stage-23: Risk Analyzer

    Estimates risk of each fix before application.

    Risk factors:
    - large code changes
    - low confidence
    - unknown strategy
    - no historical success

    This does NOT remove fixes — only annotates + adjusts confidence safely.
    """

    def __init__(self, fix_tracker=None):
        self.fix_tracker = fix_tracker

    def analyze(self, fixes):
        try:
            if not fixes or not isinstance(fixes, list):
                return fixes

            updated = []

            for f in fixes:
                try:
                    if not isinstance(f, dict):
                        continue

                    risk = 0.0

                    diff = f.get("diff_score", {})
                    if isinstance(diff, dict):
                        summary = diff.get("summary", {})
                        change_size = summary.get("total", 0)

                        if isinstance(change_size, (int, float)):
                            if change_size > 50:
                                risk += 0.4
                            elif change_size > 20:
                                risk += 0.2

                    conf = f.get("confidence", 50)
                    if conf < 40:
                        risk += 0.3
                    elif conf < 60:
                        risk += 0.15

                    strategy = f.get("strategy")
                    if not strategy:
                        risk += 0.1

                    if self.fix_tracker:
                        try:
                            success_rate = self.fix_tracker.get_score(f)
                            if success_rate is None:
                                risk += 0.1
                            elif success_rate < 0.3:
                                risk += 0.2
                        except Exception:
                            pass

                    risk = max(0.0, min(1.0, risk))

                    new_f = dict(f)
                    new_f["risk_score"] = risk

                    updated.append(new_f)

                except Exception:
                    continue

            return updated

        except Exception as e:
            log_error(f"[RISK_ANALYZER] analyze failed → {e}")
            return fixes


    def adjust_confidence(self, fixes):
        try:
            if not fixes or not isinstance(fixes, list):
                return fixes

            adjusted = []

            for f in fixes:
                try:
                    if not isinstance(f, dict):
                        continue

                    new_f = dict(f)

                    risk = new_f.get("risk_score")
                    if risk is None:
                        adjusted.append(new_f)
                        continue

                    base_conf = new_f.get("confidence", 50)

                    adjusted_conf = base_conf * (1.0 - 0.5 * risk)

                    new_f["confidence"] = max(0, min(100, adjusted_conf))

                    adjusted.append(new_f)

                except Exception:
                    continue

            adjusted.sort(key=lambda x: x.get("confidence", 0), reverse=True)

            return adjusted

        except Exception as e:
            log_error(f"[RISK_ANALYZER] adjust failed → {e}")
            return fixes