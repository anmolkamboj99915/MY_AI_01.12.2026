import json
import re
from core.functions.logging.logger import log_error


def parse_response(response, file_path, request_id=None):

    issues = []

    if not response:
        return issues

    try:
        response_text = response if isinstance(response, str) else str(response)

        # ================= FIXED JSON EXTRACTION =================
        matches = re.findall(r"\{.*?\}", response_text, re.DOTALL)
        if not matches:
            return issues

        json_str = max(matches, key=len)
        # =======================================================

        parsed = json.loads(json_str)

        if not isinstance(parsed, dict):
            return issues

        # ================= SAFE ISSUES HANDLING =================
        raw_issues = parsed.get("issues", [])
        if not isinstance(raw_issues, list):
            return issues
        # =======================================================

        for issue in raw_issues:
            if not isinstance(issue, dict):
                continue

            problem = issue.get("problem")
            if not isinstance(problem, str) or not problem.strip():
                continue

            severity = issue.get("severity", "low")
            if severity not in ["low", "medium", "high"]:
                severity = "low"

            issues.append({
                "file": file_path,
                "problem": problem,
                "severity": severity
            })

    except Exception as e:
        log_error(
            f"Reviewer parsing failed [{file_path}] → {e}",
            request_id=request_id
        )

    return issues