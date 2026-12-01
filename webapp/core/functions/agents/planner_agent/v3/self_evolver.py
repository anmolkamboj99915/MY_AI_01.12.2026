import re
from datetime import datetime

from core.functions.logging.logger import log_info, log_error
from core.functions.memory.planner_agent_memory.planner_learning.strategy_feedback import StrategyFeedback


class SelfEvolver:

    def __init__(self):
        try:
            self.feedback = StrategyFeedback()
        except Exception as e:
            log_error(f"[SELF_EVOLVER] StrategyFeedback init failed → {e}")
            self.feedback = None

    def analyze_system(self, context):
        try:
            issues = []

            if not isinstance(context, dict):
                return issues

            features = context.get("features", [])
            if not isinstance(features, list):
                features = []

            tasks = context.get("tasks", [])
            if not isinstance(tasks, list):
                tasks = []

            plan = context.get("plan")
            if not isinstance(plan, (dict, list)):
                plan = {}

            feedback = context.get("feedback")
            feedback_text = str(feedback).lower() if feedback else ""

            if not plan:
                issues.append("no_plan_generated")

            if not features:
                issues.append("missing_feature_context")

            ctx_type = str(context.get("type", "")).strip().lower()

            if ctx_type == "goal" and not tasks:
                issues.append("goal_without_tasks")

            if feedback_text:
                has_error = bool(re.search(r"\berror(s)?\b", feedback_text))

                has_negation = bool(re.search(
                    r"\b(no|without|zero|0)\b(?:\W+\w+){0,3}?\W+\berror(s)?\b",
                    feedback_text
                ))

                if has_error and not has_negation:
                    issues.append("execution_errors_detected")

            seen = set()
            ordered = []
            for i in issues:
                if i not in seen:
                    seen.add(i)
                    ordered.append(i)
            return ordered

        except Exception as e:
            log_error(f"[SELF_EVOLVER] Analysis failed → {e}")
            return []

    def suggest_improvements(self, issues):
        try:
            mapping = {
                "no_plan_generated": "Improve prompt clarity and planning logic",
                "missing_feature_context": "Enhance feature extraction before planning",
                "goal_without_tasks": "Ensure goal expansion generates tasks",
                "execution_errors_detected": "Add better validation and error handling"
            }

            improvements = []

            for issue in issues:
                suggestion = mapping.get(issue)
                if suggestion:
                    improvements.append(suggestion)

            seen = set()
            ordered = []
            for i in improvements:
                if i not in seen:
                    seen.add(i)
                    ordered.append(i)
            return ordered

        except Exception as e:
            log_error(f"[SELF_EVOLVER] Suggest failed → {e}")
            return []

    def evolve(self, identifier, context):
        try:
            if not isinstance(identifier, str) or not identifier.strip():
                identifier = "unknown"

            identifier = identifier.strip()

            if not isinstance(context, dict):
                context = {}

            issues = self.analyze_system(context)
            improvements = self.suggest_improvements(issues)

            timestamp = datetime.utcnow().isoformat()

            if not issues:
                log_info("[SELF_EVOLVER] No evolution needed")

                if self.feedback:
                    try:
                        self.feedback.record_feedback(
                            identifier=identifier,
                            success=True,
                            issues=[],
                            improvements=[],
                            metadata={
                                "source": "self_evolver",
                                "timestamp": timestamp
                            }
                        )
                    except Exception as e:
                        log_error(f"[SELF_EVOLVER] Feedback store failed → {e}")

                return {
                    "status": "stable",
                    "issues": [],
                    "improvements": []
                }

            log_info(f"[SELF_EVOLVER] Issues detected → {issues}")

            if self.feedback:
                try:
                    self.feedback.record_feedback(
                        identifier=identifier,
                        success=False,
                        issues=issues,
                        improvements=improvements,
                        metadata={
                            "source": "self_evolver",
                            "timestamp": timestamp
                        }
                    )
                except Exception as e:
                    log_error(f"[SELF_EVOLVER] Feedback store failed → {e}")

            log_info(f"[SELF_EVOLVER] Evolution suggestions → {len(improvements)}")

            return {
                "status": "needs_improvement",
                "issues": issues,
                "improvements": improvements
            }

        except Exception as e:
            log_error(f"[SELF_EVOLVER] Evolution failed → {e}")
            return {
                "status": "error",
                "issues": [],
                "improvements": []
            }