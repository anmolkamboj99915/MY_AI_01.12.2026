from core.functions.logging.logger import log_info, log_error
try:
    from ..strategy.strategy_evolver import StrategyEvolver
except Exception:
    StrategyEvolver = None


class DecisionEngine:
    """
    CORE DECISION ENGINE

    PURPOSE:
    - Select best task from available options
    - Use intelligence signals for prioritization
    - Provide safe, structured decision output

    OUTPUT FORMAT:
    {
        "action": str,
        "task": dict,
        "priority": float,
        "reason": str
    }
    """

    def __init__(self):
        
        
        try:
            self.strategy = StrategyEvolver() if StrategyEvolver else None
        except Exception as e:
            log_error(f"[DECISION] StrategyEvolver init failed → {e}")
            self.strategy = None

    # =========================
    # MAIN ENTRY
    # =========================

    def decide(self, tasks, signals=None):
        try:
            tasks = self._safe_list(tasks)
            signals = signals if isinstance(signals, dict) else {}
            
            # ---- STRATEGY SIGNALS ----
            raw_strategy = self.strategy.evolve() if self.strategy else {}
            strategy = raw_strategy if isinstance(raw_strategy, dict) else {}
            self._last_strategy = strategy
            if not tasks:
                return None

            scored = self._score_tasks(tasks, signals, strategy)

            if not scored:
                return None

            best = max(scored, key=lambda x: x["score"])

            decision = {
                "action": best.get("action"),
                "task": best.get("task"),
                "priority": round(max(best.get("score", 0.0), 0.0), 3),
                "reason": best.get("reason"),
            }

            log_info(f"[DECISION] Selected → {decision.get('action')} ({decision.get('priority')})")
                
            return decision

        except Exception as e:
            log_error(f"[DECISION] Failed → {e}")
            return None

    # =========================
    # SCORING SYSTEM
    # =========================

    def _score_tasks(self, tasks, signals, strategy):
        scored = []

        for task in tasks:
            try:
                if not isinstance(task, dict):
                    continue

                score = 0.0
                reasons = []

                # BASE PRIORITY
                base = float(task.get("priority", 1.0))
                score += base   

                # TYPE WEIGHTING
                ttype = str(task.get("type", "")).lower()

                if ttype == "bug_fix":
                    score += 3
                    reasons.append("bug_fix priority")

                elif ttype == "refactor":
                    score += 2
                    reasons.append("refactor improvement")

                elif ttype == "feature":
                    score += 1.5
                    reasons.append("feature expansion")

                elif ttype == "optimization":
                    score += 2.5
                    reasons.append("optimization boost")

                # SIGNAL BOOSTS
                score, signal_reasons = self._apply_signals(score, signals, task)
                
                
                # discourage repetition during stagnation
                if signals.get("stagnation") and task.get("type") != "feature":
                    score -= 1
                    signal_reasons.append("stagnation penalty")
                    
                # ---- STRATEGY ADAPTATION ----
                score, strategy_reasons = self._apply_strategy(score, strategy, task)
                
                reasons.extend(signal_reasons)
                reasons.extend(strategy_reasons)
                
                scored.append({
                    "task": task,
                    "action": task.get("action", "execute"),
                    "score": score,
                    "reason": ", ".join(reasons)
                })

            except Exception as e:
                log_error(f"[DECISION] Task scoring failed → {e}")

        return scored

    # =========================
    # SIGNAL INTELLIGENCE
    # =========================

    def _apply_signals(self, score, signals, task):
        reasons = []

        try:
            # RISK HANDLING
            if signals.get("risk_detected"):
                if task.get("type") == "bug_fix":
                    score += 2
                    reasons.append("risk mitigation")
                else:
                    score -= 1
                    reasons.append("risk penalty")

            # STRONG PATTERNS
            if signals.get("has_strong_patterns"):
                if task.get("type") in ["feature", "optimization"]:
                    score += 1.5
                    reasons.append("pattern confidence")

            # HIGH MISTAKE COUNT → prioritize fixes
            if signals.get("mistake_count", 0) > 3:
                if task.get("type") == "bug_fix":
                    score += 2
                    reasons.append("high mistakes → fix priority")

            # LOW PATTERN SIGNAL → exploration
            if signals.get("pattern_count", 0) == 0:
                if task.get("type") == "feature":
                    score += 1
                    reasons.append("exploration boost")
                    
            # ---- AWARENESS SIGNALS ----
            if signals.get("high_failure"):
                if task.get("type") == "bug_fix":
                    score += 2.5
                    reasons.append("failure recovery priority")
                else:
                    score -= 1.5
                    reasons.append("failure penalty")

            if signals.get("stagnation"):
                if task.get("type") == "feature":
                    score += 1.5
                    reasons.append("anti-stagnation exploration")

        except Exception as e:
            log_error(f"[DECISION] Signal application failed → {e}")

        return score, reasons
    
    
    def _apply_strategy(self, score, strategy, task):
        reasons = []

        try:
            if not isinstance(strategy, dict):
                return score, reasons

            ttype = str(task.get("type") or "").lower()

            # BOOST SUCCESSFUL TYPES
            if ttype in strategy.get("boost_types", []):
                score += 1.5
                reasons.append("strategy boost")

            # PENALIZE FAILING TYPES
            if ttype in strategy.get("penalize_types", []):
                score -= 1.5
                reasons.append("strategy penalty")

        except Exception as e:
            log_error(f"[DECISION] Strategy application failed → {e}")
        
        return score, reasons

    # =========================
    # UTILS
    # =========================

    def _safe_list(self, data):
        if isinstance(data, (list, tuple, set)):
            return list(data)
        return []