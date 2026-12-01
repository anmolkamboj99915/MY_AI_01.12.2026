class ErrorCluster:
    """
    PURPOSE:
    - Reduce duplicate / redundant issues
    - Prevent multiple fixes for same root cause

    STRATEGY:
    - Cluster based on normalized message + type
    - Keep first occurrence (most relevant)

    GUARANTEE:
    - Deterministic output
    - Never raises exception
    """

    def cluster(self, issues: list) -> list:
        if not issues or not isinstance(issues, list):
            return []

        seen = set()
        clustered = []

        try:
            for issue in issues:
                if not isinstance(issue, dict):
                    continue

                issue_type = str(issue.get("type", "")).lower()
                detail = str(issue.get("detail", "")).strip().lower()

                # normalize message (avoid long noisy strings)
                key = (issue_type, detail[:120])

                if key in seen:
                    continue

                seen.add(key)
                clustered.append(issue)

        except Exception:
            # fail-safe: return original issues if something goes wrong
            return issues

        return clustered