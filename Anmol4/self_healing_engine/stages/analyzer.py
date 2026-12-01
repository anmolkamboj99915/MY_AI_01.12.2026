from config.settings import Settings
from core.logger import log_error

from tools.lint_runner import run_lint
from tools.type_checker import run_type_check
from tools.security_scanner import run_security

import ast


class Analyzer:
    """
    PURPOSE:
    - Detect ALL possible issues
    - Normalize them into structured format
    - Ensure Fixer receives clean, consistent input
    """

    def run(self, code: str) -> list:
        issues = []

        # ------------------ SYNTAX CHECK ------------------ #
        try:
            ast.parse(code)
        except SyntaxError as e:
            issues.append({
                "type": "syntax",
                "detail": str(e),
                "source": "ast"
            })
        except Exception as e:
            log_error(f"[ANALYZER] AST failed: {e}")

        # ------------------ LINT ------------------ #
        try:
            lint_issues = run_lint(code) or []
            for item in lint_issues:
                issues.append({
                    "type": "lint",
                    "detail": str(item),
                    "source": "lint_runner"
                })
        except Exception as e:
            log_error(f"[ANALYZER] Lint failed: {e}")

        # ------------------ TYPE CHECK ------------------ #
        try:
            if Settings.ENABLE_TYPE_CHECK:
                type_issues = run_type_check(code) or []
                for item in type_issues:
                    issues.append({
                        "type": "type",
                        "detail": str(item),
                        "source": "type_checker"
                    })
        except Exception as e:
            log_error(f"[ANALYZER] Type check failed: {e}")

        # ------------------ SECURITY ------------------ #
        try:
            if Settings.ENABLE_SECURITY_SCAN:
                sec_issues = run_security(code) or []
                for item in sec_issues:
                    issues.append({
                        "type": "security",
                        "detail": str(item),
                        "source": "security_scanner"
                    })
        except Exception as e:
            log_error(f"[ANALYZER] Security scan failed: {e}")

        # ------------------ LOGICAL (AI HINT LAYER) ------------------ #
        has_syntax_error = any(i.get("type") == "syntax" for i in issues)

        if not has_syntax_error and len(issues) < 20:
            issues.append({
                "type": "logic_check",
                "detail": "check for logical flaws, edge cases, missing validation",
                "source": "ai_hint"
            })

        # ------------------ DEDUPLICATION ------------------ #
        unique = []
        seen = set()

        for issue in issues:
            try:
                issue_type = issue.get("type")
                detail = str(issue.get("detail", "")).strip().lower()

                key = (issue_type, detail)

                if key not in seen:
                    seen.add(key)

                    unique.append({
                        "type": issue_type,
                        "detail": detail,
                        "source": issue.get("source")
                    })

            except Exception:
                continue

        # ✅ enforce max issues limit (prevents overload)
        max_issues = getattr(Settings, "MAX_ISSUES", 20)
        return unique[:max_issues]