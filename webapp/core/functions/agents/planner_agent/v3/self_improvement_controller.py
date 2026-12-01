from core.functions.logging.logger import log_info, log_error

from .self_evolver import SelfEvolver


class SelfImprovementController:
    """
    Minimal safe controller for self-improvement loop
    """

    def __init__(self):
        try:
            self.evolver = SelfEvolver()
        except Exception as e:
            log_error(f"[SELF_IMPROVEMENT] Evolver init failed → {e}")
            self.evolver = None

    def improve(self, identifier, context):
        try:
            if not isinstance(identifier, str) or not identifier.strip():
                identifier = "unknown"
            else:
                identifier = identifier.strip()

            if not isinstance(context, dict):
                context = {}

            if self.evolver is None:
                return {
                    "status": "disabled",
                    "issues": [],
                    "improvements": []
                }

            try:
                result = self.evolver.evolve(identifier, context)
            except Exception as e:
                log_error(f"[SELF_IMPROVEMENT] Evolver execution failed → {e}")
                return {
                    "status": "error",
                    "issues": [],
                    "improvements": []
                }

            if not isinstance(result, dict) or not result:
                return {
                    "status": "stable",
                    "issues": [],
                    "improvements": []
                }

            status = result.get("status", "error")
            issues = result.get("issues", [])
            improvements = result.get("improvements", [])

            if not isinstance(status, str) or not status.strip():
                status = "error"
            else:
                status = status.strip().lower()

            # ✅ enforce allowed states
            allowed_status = {"stable", "needs_improvement", "error"}

            if status not in allowed_status:
                status = "error"

            if not isinstance(issues, list):
                issues = []

            if not isinstance(improvements, list):
                improvements = []

            # sanitize values
            clean_issues = []
            seen_issues = set()
            for i in issues:
                if not isinstance(i, (str, int, float)):
                    continue
                s = str(i).strip()
                if not s:
                    continue

                key = s.lower()

                if key in ("none", "null", "undefined"):
                    continue

                if key not in seen_issues:
                    seen_issues.add(key)
                    clean_issues.append(s)

            clean_improvements = []
            seen_improvements = set()
            for i in improvements:
                if not isinstance(i, (str, int, float)):
                    continue
                s = str(i).strip()
                
                if not s:
                    continue
                
                key = s.lower()

                if key in ("none", "null", "undefined"):
                    continue

                if key not in seen_improvements:
                    seen_improvements.add(key)
                    clean_improvements.append(s)

            log_info(f"[SELF_IMPROVEMENT] Status → {status}")

            if clean_issues:
                log_info(f"[SELF_IMPROVEMENT] Issues → {clean_issues}")

            return {
                "status": status,
                "issues": clean_issues,
                "improvements": clean_improvements
            }

        except Exception as e:
            log_error(f"[SELF_IMPROVEMENT] Failed → {e}")
            return {
                "status": "error",
                "issues": [],
                "improvements": []
            }