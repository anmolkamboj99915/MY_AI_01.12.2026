from core.functions.logging.logger import log_info


class FeedbackMemory:
    """
    Stage 28 — Feedback Loop Memory

    Purpose:
    - capture real-world effectiveness of knowledge
    - store which knowledge helped fix issues

    Source:
    - DebuggerAgent
    - FixerAgent
    - CodeGenerator success/failure

    RULES:
    - lightweight
    - no external calls
    - no control logic
    """

    MAX_ENTRIES = 200

    def __init__(self):
        self._entries = []

    def store(self, query, techs, intent, success=True, signal=None):
        try:
            if not isinstance(query, str) or not query.strip():
                return

            entry = {
                "query": query.strip().lower(),
                "techs": (
                    sorted([str(t).strip().lower() for t in techs if t])
                    if isinstance(techs, (list, tuple, set))
                    else ([str(techs).strip().lower()] if techs else [])
                ),
                "intent": str(intent or "").strip().lower(),
                "success": bool(success),
                "signal": signal or ""
            }

            # dedup
            for e in self._entries:
                if (
                    e["query"] == entry["query"]
                    and e["intent"] == entry["intent"]
                    and e["success"] == entry["success"]
                    and e["techs"] == entry["techs"]
                ):
                    return

            if len(self._entries) >= self.MAX_ENTRIES:
                self._entries.pop(0)

            self._entries.append(entry)

            log_info(f"[FEEDBACK_MEMORY] stored={len(self._entries)}")

        except Exception:
            pass

    def get_all(self):
        return list(self._entries)