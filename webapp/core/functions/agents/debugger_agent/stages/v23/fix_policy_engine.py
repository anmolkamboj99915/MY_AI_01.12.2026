from core.functions.logging.logger import log_error


class FixPolicyEngine:
    """
    Stage-23: Fix Policy Engine

    Adjusts fix ranking using learned strategy performance.

    Does NOT:
    - generate fixes
    - mutate fix structure beyond confidence
    - break existing ranking pipeline

    Only:
    - reweights confidence using StrategyMemory
    """

    def __init__(self, strategy_memory):
        self.strategy_memory = strategy_memory

    def apply(self, fixes):
        """
        Apply policy adjustments to fixes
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

                    strategy = new_f.get("strategy") or new_f.get("type") or "default"
                    new_f["strategy"] = strategy

                    strat_score = self.strategy_memory.score(strategy)

                    base_conf = new_f.get("confidence", 50)

                    adjusted_conf = base_conf * (0.75 + 0.5 * strat_score)

                    adjusted_conf = max(0, min(100, adjusted_conf))

                    new_f["confidence"] = adjusted_conf

                    adjusted.append(new_f)

                except Exception:
                    continue

            # re-sort after policy adjustment
            adjusted.sort(key=lambda x: x.get("confidence", 0), reverse=True)

            return adjusted

        except Exception as e:
            log_error(f"[FIX_POLICY] apply failed → {e}")
            return fixes