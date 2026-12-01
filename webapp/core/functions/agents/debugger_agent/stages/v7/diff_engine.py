import difflib
from core.functions.logging.logger import log_error


class DiffEngine:
    """
    Stage-7: Code Difference Engine

    Provides:
    - unified diff
    - change summary
    """

    def generate_diff(self, old_code, new_code, file_path=None):
        try:
            if not isinstance(old_code, str):
                old_code = str(old_code or "")

            if not isinstance(new_code, str):
                new_code = str(new_code or "")

            old_lines = old_code.splitlines()
            new_lines = new_code.splitlines()

            diff = list(
                difflib.unified_diff(
                    old_lines,
                    new_lines,
                    fromfile=f"{file_path or 'old'}",
                    tofile=f"{file_path or 'new'}",
                    lineterm=""
                )
            )

            changes = self._extract_changes(diff)

            return {
                "diff": "\n".join(diff),
                "changes": changes,
                "summary": self._build_summary(changes)
            }

        except Exception as e:
            log_error(f"[DIFF_ENGINE] Failed → {e}")
            return {
                "diff": "",
                "changes": [],
                "summary": {}
            }

    def _extract_changes(self, diff_lines):
        changes = []

        try:
            for line in diff_lines:
                # ✅ FIX: ignore metadata lines properly
                if line.startswith("+++ ") or line.startswith("--- ") or line.startswith("@@"):
                    continue

                if line.startswith("+"):
                    changes.append({
                        "type": "added",
                        "content": line[1:]
                    })
                elif line.startswith("-"):
                    changes.append({
                        "type": "removed",
                        "content": line[1:]
                    })

        except Exception as e:
            log_error(f"[DIFF_ENGINE] Change extraction failed → {e}")

        return changes

    def _build_summary(self, changes):
        try:
            added = sum(1 for c in changes if c.get("type") == "added")
            removed = sum(1 for c in changes if c.get("type") == "removed")

            return {
                "added_lines": added,
                "removed_lines": removed,
                "total_changes": added + removed
            }

        except Exception as e:
            log_error(f"[DIFF_ENGINE] Summary failed → {e}")
            return {}