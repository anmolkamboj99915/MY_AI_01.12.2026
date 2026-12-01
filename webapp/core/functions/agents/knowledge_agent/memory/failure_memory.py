from core.functions.logging.logger import log_info


class FailureMemory:
    """
    Stage 13 — Failure Memory

    Purpose:
    - track failed knowledge retrieval cases
    - help future:
        • learning triggers
        • gap detection
        • adaptive retrieval

    Storage format:
    [
        {
            "query": "...",
            "techs": [...],
            "intent": "..."
        }
    ]
    """

    MAX_ENTRIES = 100

    def __init__(self):
        self._failures = []
        self._seen = set()

    def store(self, query, techs, intent):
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
            }
            
            key = (
                entry["query"],
                tuple(entry["techs"]),
                entry["intent"]
            )

            # ---------------------------
            # DEDUP (by query + techs + intent)
            # ---------------------------
            if key in self._seen:
                return

            # ---------------------------
            # LIMIT SIZE
            # ---------------------------
            if len(self._failures) >= self.MAX_ENTRIES:
                old = self._failures.pop(0)

                old_key = (
                    old["query"],
                    tuple(old["techs"]),
                    old["intent"]
                )

                self._seen.discard(old_key)

            self._failures.append(entry)
            self._seen.add(key)

            log_info(f"[FAILURE_MEMORY] stored → {len(self._failures)} entries")

        except Exception:
            pass

    def get_all(self):
        return list(self._failures)