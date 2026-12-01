class Prioritizer:
    """
    PURPOSE:
    - Sort issues based on severity
    - Ensure correct fixing order

    STRATEGY:
    - Primary: issue type priority
    - Secondary: normalized detail length (tie-breaker)

    GUARANTEE:
    - Deterministic ordering
    - Never raises exception
    """

    PRIORITY_MAP = {
        "syntax": 1,
        "runtime": 2,
        "type": 3,
        "security": 4,
        "lint": 5,
        "logic_check": 6
    }

    def sort(self, issues: list) -> list:
        if not issues or not isinstance(issues, list):
            return []

        try:
            return sorted(
                issues,
                key=lambda x: self._safe_key(x)
            )
        except Exception:
            return issues

    # ------------------ INTERNAL ------------------ #

    def _safe_key(self, issue):
        try:
            priority = self._get_priority(issue)

            if isinstance(issue, dict):
                detail = str(issue.get("detail", "")).strip()
                return (priority, len(detail), detail)

            return (priority, 999, "")
        except Exception:
            return (999, 999, "")

    def _get_priority(self, issue: dict) -> int:
        if not isinstance(issue, dict):
            return 999

        issue_type = str(issue.get("type", "")).lower()
        return self.PRIORITY_MAP.get(issue_type, 999)