from memory.history_store import HistoryStore
from core.logger import log_error
from config.settings import Settings
import json


class ContextBuilder:
    def __init__(self, max_items=5):
        self.history = HistoryStore(
            path=Settings.HISTORY_PATH,
            max_entries=Settings.HISTORY_LIMIT
        )
        self.max_items = max_items

    def build(self) -> str:
        try:
            history = self.history.load()

            if not history:
                return ""

            recent = history[-self.max_items:]
            context_parts = []

            for idx, item in enumerate(recent, start=1):
                if not isinstance(item, dict):
                    continue

                # ✅ support multiple formats
                before = (
                    item.get("before")
                    or item.get("code_snapshot")
                    or ""
                )

                patches = (
                    item.get("patches")
                    or item.get("fix")
                    or []
                )

                patch_summary = self._summarize_patch(patches)

                context_parts.append(
                    f"[PAST FIX {idx}]\n"
                    f"CODE BEFORE:\n{self._truncate(before)}\n\n"
                    f"PATCHES:\n{self._truncate(patch_summary)}"
                )

            return "\n\n".join(context_parts)

        except Exception as e:
            log_error(f"[CONTEXT] Build failed: {e}")
            return ""

    # ------------------ INTERNAL ------------------ #

    def _truncate(self, text: str, limit: int = 500) -> str:
        if not text:
            return ""

        if len(text) > limit:
            return text[:limit] + "\n... (truncated)"

        return text

    def _summarize_patch(self, patch_data) -> str:
        """
        Convert patch data into deterministic readable format
        """
        try:
            if not patch_data:
                return "None"

            # ✅ deterministic serialization
            return json.dumps(patch_data, sort_keys=True, default=str)

        except Exception:
            return "Invalid patch data"