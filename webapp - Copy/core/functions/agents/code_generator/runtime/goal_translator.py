from core.functions.logging.logger import log_info, log_error


class GoalTranslator:
    """
    GOAL → TASK TRANSLATOR

    PURPOSE:
    - Convert system signals into actionable tasks
    - Provide structured inputs for decision engine

    OUTPUT:
    List of tasks
    """

    def __init__(self):
        pass

    # =========================
    # MAIN ENTRY
    # =========================

    def translate(self, signals=None):
        try:
            signals = signals if isinstance(signals, dict) else {}

            tasks = []

            # STEP 1: Detect system needs
            tasks.extend(self._handle_risk(signals))
            tasks.extend(self._handle_growth(signals))
            tasks.extend(self._handle_optimization(signals))
            tasks.extend(self._handle_exploration(signals))
            tasks.extend(self._handle_failure(signals))
            tasks.extend(self._handle_stagnation(signals))
            tasks = self._deduplicate(tasks)

            log_info(f"[GOAL_TRANSLATOR] Tasks generated → {len(tasks)}")

            return tasks

        except Exception as e:
            log_error(f"[GOAL_TRANSLATOR] Translation failed → {e}")
            return []

    # =========================
    # TASK GENERATORS
    # =========================

    def _handle_risk(self, signals):
        tasks = []

        try:
            if signals.get("risk_detected"):
                tasks.append({
                    "type": "bug_fix",
                    "action": "analyze_and_fix_issues",
                    "priority": 5.0,
                    "data": {
                        "reason": "system detected risks"
                    }
                })
        except Exception as e:
            log_error(f"[GOAL_TRANSLATOR] Risk handling failed → {e}")

        return tasks

    def _handle_growth(self, signals):
        tasks = []

        try:
            if signals.get("has_strong_patterns"):
                tasks.append({
                    "type": "feature",
                    "action": "expand_features_from_patterns",
                    "priority": 3.5,
                    "data": {
                        "reason": "strong reusable patterns found"
                    }
                })
        except Exception as e:
            log_error(f"[GOAL_TRANSLATOR] Growth handling failed → {e}")

        return tasks

    def _handle_optimization(self, signals):
        tasks = []

        try:
            if signals.get("pattern_count", 0) > 3:
                tasks.append({
                    "type": "optimization",
                    "action": "optimize_existing_code",
                    "priority": 3.0,
                    "data": {
                        "reason": "high pattern density"
                    }
                })
        except Exception as e:
            log_error(f"[GOAL_TRANSLATOR] Optimization handling failed → {e}")

        return tasks

    def _handle_exploration(self, signals):
        tasks = []

        try:
            if signals.get("pattern_count", 0) == 0:
                tasks.append({
                    "type": "feature",
                    "action": "explore_new_capabilities",
                    "priority": 2.5,
                    "data": {
                        "reason": "no patterns available"
                    }
                })
        except Exception as e:
            log_error(f"[GOAL_TRANSLATOR] Exploration handling failed → {e}")

        return tasks
    
    def _handle_failure(self, signals):
        tasks = []

        try:
            if signals.get("high_failure"):
                tasks.append({
                    "type": "bug_fix",
                    "action": "deep_diagnose_system",
                    "priority": 5.5,
                    "data": {
                        "reason": "high failure detected"
                    }
                })
        except Exception:
            pass

        return tasks


    def _handle_stagnation(self, signals):
        tasks = []

        try:
            if signals.get("stagnation"):
                tasks.append({
                    "type": "feature",
                    "action": "force_exploration_mode",
                    "priority": 4.5,
                    "data": {
                        "reason": "system stagnation"
                    }
                })
        except Exception:
            pass

        return tasks

    # =========================
    # UTILS
    # =========================

    def _deduplicate(self, tasks):
        try:
            seen = set()
            unique = []

            for task in tasks:
                if not isinstance(task, dict):
                    continue

                key = (
                    str(task.get("type")),
                    str(task.get("action"))
                )

                if key not in seen:
                    seen.add(key)
                    unique.append(task)

            return unique

        except Exception as e:
            log_error(f"[GOAL_TRANSLATOR] Deduplication failed → {e}")
            return tasks