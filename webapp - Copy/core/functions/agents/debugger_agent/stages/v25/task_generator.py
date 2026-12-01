from core.functions.logging.logger import log_error


class TaskGenerator:

    def generate(self, state=None, context=None):
        try:
            if not isinstance(state, dict):
                state = {}

            tasks = []

            tasks.extend(self._error_based_tasks(state))
            tasks.extend(self._confidence_tasks(state))
            tasks.extend(self._risk_tasks(state))
            tasks.extend(self._health_tasks(state))

            return self._deduplicate(tasks)

        except Exception as e:
            log_error(f"[STAGE25] Task generation failed → {e}")
            return []

    def _error_based_tasks(self, state):
        tasks = []
        try:
            error_count = state.get("error_count", 0)

            if error_count > 0:
                tasks.append({
                    "type": "improvement_task",
                    "action": "analyze_error_patterns",
                    "priority": 4,
                    "reason": "errors_detected"
                })

            if error_count > 10:
                tasks.append({
                    "type": "improvement_task",
                    "action": "optimize_debugging_strategy",
                    "priority": 3,
                    "reason": "high_error_volume"
                })

        except Exception:
            pass

        return tasks

    def _confidence_tasks(self, state):
        tasks = []
        try:
            avg_conf = state.get("avg_confidence", 0)

            if avg_conf < 50:
                tasks.append({
                    "type": "improvement_task",
                    "action": "improve_fix_quality",
                    "priority": 3,
                    "reason": "low_confidence"
                })

            if avg_conf < 30:
                tasks.append({
                    "type": "improvement_task",
                    "action": "retrain_fix_generation",
                    "priority": 2,
                    "reason": "very_low_confidence"
                })

        except Exception:
            pass

        return tasks

    def _risk_tasks(self, state):
        tasks = []
        try:
            risk = state.get("risk_level")

            if risk == "high":
                tasks.append({
                    "type": "improvement_task",
                    "action": "reduce_fix_risk",
                    "priority": 2,
                    "reason": "high_risk_detected"
                })

            elif risk == "medium":
                tasks.append({
                    "type": "improvement_task",
                    "action": "stabilize_fixes",
                    "priority": 4,
                    "reason": "moderate_risk"
                })

        except Exception:
            pass

        return tasks

    def _health_tasks(self, state):
        tasks = []
        try:
            health = state.get("health")

            if health == "critical":
                tasks.append({
                    "type": "improvement_task",
                    "action": "system_recovery",
                    "priority": 1,
                    "reason": "critical_health"
                })

            elif health == "degrading":
                tasks.append({
                    "type": "improvement_task",
                    "action": "stabilize_pipeline",
                    "priority": 3,
                    "reason": "degrading_performance"
                })

            elif health == "minor_issues":
                tasks.append({
                    "type": "improvement_task",
                    "action": "incremental_improvement",
                    "priority": 5,
                    "reason": "minor_issues_detected"
                })

        except Exception:
            pass

        return tasks

    def _deduplicate(self, tasks):
        seen = set()
        result = []

        for t in tasks:
            if not isinstance(t, dict):
                continue

            key = (
                t.get("type"),
                t.get("action"),
                t.get("reason")
            )

            if key not in seen:
                seen.add(key)
                result.append(t)

        return result