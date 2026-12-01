from utils.diff_helper import get_diff
from config.settings import Settings


class PatchApplier:
    """
    PURPOSE:
    - Apply structured patches safely
    - Prevent unintended replacements
    - Ensure deterministic modifications

    SUPPORTED PATCH TYPES:
    - replace
    - insert_after
    - insert_before
    """

    def apply(self, code: str, patches: list) -> str:
        updated_code = code
        original_code = code

        for patch in patches:
            try:
                p_type = patch.get("type")

                if p_type == "replace":
                    updated_code = self._safe_replace(
                        updated_code,
                        patch.get("target"),
                        patch.get("replacement")
                    )

                elif p_type == "insert_after":
                    updated_code = self._insert_after(
                        updated_code,
                        patch.get("target"),
                        patch.get("content")
                    )

                elif p_type == "insert_before":
                    updated_code = self._insert_before(
                        updated_code,
                        patch.get("target"),
                        patch.get("content")
                    )

            except Exception:
                continue

        # ✅ no-op detection
        if updated_code == original_code:
            return None

        # ✅ change ratio safety
        try:
            change_ratio = abs(len(updated_code) - len(original_code)) / max(len(original_code), 1)
        except Exception:
            change_ratio = 0

        if change_ratio > getattr(Settings, "MAX_CHANGE_RATIO", 0.4):
            if any(
                p.get("type") == "replace" and p.get("target", "").strip() == original_code.strip()
                for p in patches
            ):
                pass
            else:
                return None

        _ = get_diff(original_code, updated_code)

        return updated_code

    # ------------------ INTERNAL METHODS ------------------ #

    def _safe_replace(self, code: str, target: str, replacement: str) -> str:
        if not target or replacement is None:
            return code

        if not isinstance(replacement, str):
            return code

        # full file replace (strict)
        if target.strip() == code.strip():
            if replacement.strip() != code.strip():
                return replacement
            return code

        # relaxed full-file match
        if target.strip().replace("\r\n", "\n") == code.strip().replace("\r\n", "\n"):
            if replacement.strip() != code.strip():
                return replacement
            return code

        # 🔥 FIX 1: normalized fallback (whitespace-insensitive)
        if target not in code:
            normalized_target = target.strip()
            lines = code.splitlines(keepends=False)

            for i, line in enumerate(lines):
                if line.strip() == normalized_target:
                    lines[i] = replacement
                    return "\n".join(lines)

            return code

        # 🔥 FIX 2: allow multiple matches → replace first only
        index = code.find(target)
        if index == -1:
            return code

        return code[:index] + replacement + code[index + len(target):]

    def _insert_after(self, code: str, target: str, content: str) -> str:
        if not target or not content:
            return code

        lines = code.splitlines(keepends=False)

        for i, line in enumerate(lines):
            if line.strip() == target.strip():
                insertion_lines = content.rstrip("\n").split("\n")
                for line_content in reversed(insertion_lines):
                    lines.insert(i + 1, line_content)
                return "\n".join(lines) + "\n"

        return code

    def _insert_before(self, code: str, target: str, content: str) -> str:
        if not target or not content:
            return code

        lines = code.splitlines(keepends=False)

        for i, line in enumerate(lines):
            if line.strip().startswith(target.strip()):
                insertion_lines = content.rstrip("\n").split("\n")
                for line_content in reversed(insertion_lines):
                    lines.insert(i, line_content)
                return "\n".join(lines) + "\n"
        # fallback: try global insertion at top if target not found
        if target.strip().startswith("def "):
            insertion_lines = content.rstrip("\n").split("\n")
            return "\n".join(insertion_lines + [""] + lines) + "\n"
        
        return code