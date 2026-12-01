import json

from datetime import datetime

from core.functions.logging.logger import log_info, log_error
from core.functions.agents.planner_agent.v3.goal_memory_handler import GoalMemoryHandler


class StrategyFeedback:

    def __init__(self):
        self.goal_handler = GoalMemoryHandler()

    def record_feedback(
        self,
        identifier,
        success=True,
        issues=None,
        improvements=None,
        metadata=None
    ):
        try:
            if not identifier:
                log_error("[FEEDBACK] Invalid identifier")
                return None

            issues = issues if isinstance(issues, list) else []
            improvements = improvements if isinstance(improvements, list) else []
            metadata = metadata if isinstance(metadata, dict) else {}

            feedback_entry = {
                "success": bool(success),
                "issues": [str(i) for i in issues],
                "improvements": [str(i) for i in improvements],
                "metadata": metadata,
                "timestamp": datetime.utcnow().isoformat()
            }

            goal = self.goal_handler.get_goal(identifier)

            if goal:
                # safer string formatting
                feedback_text = json.dumps({
                    "success": success,
                    "issues": [str(i) for i in issues],
                    "improvements": [str(i) for i in improvements]
                })

                self.goal_handler.add_feedback(identifier, feedback_text)

                if success:
                    current = goal.get("progress", 0.0)

                    # ensure numeric
                    try:
                        current = float(current)
                    except Exception:
                        current = 0.0

                    new_progress = min(1.0, current + 0.2)
                    self.goal_handler.update_progress(identifier, new_progress)

                    if new_progress >= 1.0:
                        self.goal_handler.update_status(identifier, "done")

            log_info(f"[FEEDBACK] Recorded → {identifier}")

            return feedback_entry

        except Exception as e:
            log_error(f"[FEEDBACK] Failed → {e}")
            return None

    def analyze_failure(self, identifier, error_message):
        try:
            return self.record_feedback(
                identifier=identifier,
                success=False,
                issues=[str(error_message)] if error_message else [],
                improvements=["Improve planning strategy", "Check edge cases"]
            )
        except Exception as e:
            log_error(f"[FEEDBACK] Failure analysis error → {e}")
            return None

    def analyze_success(self, identifier):
        try:
            return self.record_feedback(
                identifier=identifier,
                success=True,
                improvements=["Reuse this strategy", "Optimize further"]
            )
        except Exception as e:
            log_error(f"[FEEDBACK] Success analysis error → {e}")
            return None