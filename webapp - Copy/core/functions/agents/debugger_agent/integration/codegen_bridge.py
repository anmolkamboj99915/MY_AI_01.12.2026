from core.functions.logging.logger import log_info, log_error


class CodegenBridge:
    """
    Bridge inside DebuggerAgent → communicates back to CodeGenerator
    """

    def __init__(self):
        pass

    def format_result(self, debug_result):
        try:
            if not isinstance(debug_result, dict):
                log_error("[DEBUGGER_CODEGEN_BRIDGE] Invalid debug_result")
                return self._fallback()

            # ✅ FIX: merge both keys safely
            issues = []
            if isinstance(debug_result.get("errors"), list):
                issues.extend(debug_result["errors"])
            if isinstance(debug_result.get("issues"), list):
                issues.extend(debug_result["issues"])

            fixes = debug_result.get("fixes", [])

            if not isinstance(fixes, list):
                fixes = []

            # Normalize issues
            clean_issues = []
            seen_issues = set()

            for item in issues:
                if isinstance(item, dict):
                    msg = item.get("message") or item.get("error")
                else:
                    msg = item

                if isinstance(msg, str):
                    msg = msg.strip()
                    if not msg:
                        continue

                    key = msg.lower().replace(".", "").replace(":", "")
                    if key not in seen_issues:
                        seen_issues.add(key)
                        clean_issues.append(msg)

            # Normalize fixes
            clean_fixes = []
            seen_fixes = set()

            for item in fixes:
                if isinstance(item, dict):
                    fix = item.get("fix") or item.get("code")
                else:
                    fix = item

                if isinstance(fix, str):
                    fix = fix.strip()
                    if not fix:
                        continue

                    key = fix.lower().replace(".", "").replace(":", "")
                    if key not in seen_fixes:
                        seen_fixes.add(key)
                        clean_fixes.append(fix)

            if not clean_issues and not clean_fixes:
                log_info("[DEBUGGER_CODEGEN_BRIDGE] No issues/fixes detected")

            return {
                "issues": clean_issues[:20],
                "fixes": clean_fixes[:20],
                "meta": {
                    "source": "debugger_agent",
                    "count_issues": len(clean_issues),
                    "count_fixes": len(clean_fixes)
                }
            }

        except Exception as e:
            log_error(f"[DEBUGGER_CODEGEN_BRIDGE] format_result failed → {e}")
            return self._fallback()

    def should_trigger_fix_loop(self, result):
        try:
            if not isinstance(result, dict):
                return False

            issues = result.get("issues", [])
            if not isinstance(issues, list):
                return False

            critical_keywords = [
                "error", "exception", "failed", "missing",
                "undefined", "not found", "invalid", "syntax"
            ]

            for issue in issues:
                if not isinstance(issue, str):
                    continue
                lower = issue.lower()
                if any(k in lower for k in critical_keywords):
                    return True

            return False

        except Exception as e:
            log_error(f"[DEBUGGER_CODEGEN_BRIDGE] fix loop check failed → {e}")
            return False

    def build_retry_hint(self, result):
        try:
            if not isinstance(result, dict):
                return ""

            issues = result.get("issues", [])
            fixes = result.get("fixes", [])

            lines = []

            for issue in issues[:3]:
                if isinstance(issue, str) and issue.strip():
                    lines.append(f"- Issue: {issue.strip()}")

            for fix in fixes[:3]:
                if isinstance(fix, str) and fix.strip():
                    lines.append(f"- Fix: {fix.strip()}")

            if not lines:
                return ""

            return (
                "DEBUGGER FIX REQUIRED:\n\n"
                + "\n".join(lines)
                + "\n\nFix all issues properly\n"
                "Do not repeat same mistake\n\n"
                "Ensure code runs correctly"
            )

        except Exception as e:
            log_error(f"[DEBUGGER_CODEGEN_BRIDGE] retry hint failed → {e}")
            return ""

    def _fallback(self):
        return {
            "issues": ["Debugger bridge failed"],
            "fixes": [],
            "meta": {"fallback": True}
        }