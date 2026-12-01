from core.functions.logging.logger import log_error


class ChangeClassifier:
    """
    Stage-12: Change Classification Engine
    """

    def classify(self, changes):
        results = []

        try:
            if not isinstance(changes, list):
                return results

            for change in changes:
                if not isinstance(change, dict):
                    continue

                content = str(change.get("content") or "").strip()
                if not content or len(content) < 2:
                    continue

                # Normalize type
                ctype = str(change.get("type") or "").lower()
                if ctype not in ("added", "removed", "modified"):
                    ctype = "unknown"

                category, confidence = self._classify_content(content)

                results.append({
                    "type": ctype,
                    "content": content,
                    "category": category,
                    "confidence": confidence
                })

            return results

        except Exception as e:
            log_error(f"[CHANGE_CLASSIFIER] Failed → {e}")
            return results

    # -------------------------------------------------
    # Core Classification Logic
    # -------------------------------------------------

    def _classify_content(self, content):
        try:
            lower = content.lower()

            # -----------------------------
            # Import Fix
            # -----------------------------
            if lower.startswith("import ") or lower.startswith("from "):
                return "import_fix", 90

            # -----------------------------
            # Comment / Noise
            # -----------------------------
            if lower.startswith("#"):
                return "comment", 80

            # -----------------------------
            # Suspicious Patterns
            # -----------------------------
            if any(k in lower for k in [
                "todo",
                "hack",
                "temporary",
                "fix manually"
            ]):
                return "suspicious", 85

            # -----------------------------
            # Logic Change (PRIORITY FIXED)
            # -----------------------------
            if any(k in lower for k in [
                "def ",
                "class ",
                "return ",
                "=",
                "if ",
                "for ",
                "while "
            ]):
                return "logic_change", 80

            # -----------------------------
            # Bug Fix Indicators
            # -----------------------------
            if any(k in lower for k in [
                "none",
                "null",
                "exception",
                "error",
                "fix",
                "handle"
            ]):
                return "bug_fix", 75

            # -----------------------------
            # Refactor
            # -----------------------------
            if any(k in lower for k in [
                "rename",
                "refactor",
                "cleanup"
            ]):
                return "refactor", 70

            # -----------------------------
            # Default
            # -----------------------------
            return "unknown", 40

        except Exception:
            return "unknown", 0