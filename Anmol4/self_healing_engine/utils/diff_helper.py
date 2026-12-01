import difflib

from core.logger import log_error


def generate_diff(old_code: str, new_code: str) -> str:
    if old_code is None:
        old_code = ""
    if new_code is None:
        new_code = ""

    try:
        old_lines = old_code.splitlines(keepends=True)
        new_lines = new_code.splitlines(keepends=True)

        diff = difflib.unified_diff(
            old_lines,
            new_lines,
            fromfile="before.py",
            tofile="after.py",
            lineterm=""
        )

        return "".join(diff)

    except Exception as e:
        log_error(f"[DIFF] Generation failed: {e}")
        return ""


def has_changes(old_code: str, new_code: str) -> bool:
    if old_code is None:
        old_code = ""
    if new_code is None:
        new_code = ""

    # ✅ strict comparison (core system must be exact)
    return old_code != new_code


def summarize_changes(old_code: str, new_code: str) -> dict:
    if old_code is None:
        old_code = ""
    if new_code is None:
        new_code = ""

    try:
        old_lines = old_code.splitlines()
        new_lines = new_code.splitlines()

        matcher = difflib.SequenceMatcher(None, old_lines, new_lines)

        added = 0
        removed = 0

        for tag, i1, i2, j1, j2 in matcher.get_opcodes():
            if tag == "insert":
                added += (j2 - j1)
            elif tag == "delete":
                removed += (i2 - i1)
            elif tag == "replace":
                removed += (i2 - i1)
                added += (j2 - j1)

        return {
            "added_lines": added,
            "removed_lines": removed,
            "changed": old_code != new_code
        }

    except Exception as e:
        log_error(f"[DIFF] Summary failed: {e}")
        return {
            "added_lines": 0,
            "removed_lines": 0,
            "changed": False
        }


def get_diff(old: str, new: str) -> str:
    """
    Lightweight diff for internal validation (used by PatchApplier)
    """
    try:
        return "\n".join(difflib.unified_diff(
            old.splitlines(keepends=True),
            new.splitlines(keepends=True),
            lineterm=""
        ))
    except Exception as e:
        log_error(f"[DIFF] get_diff failed: {e}")
        return ""