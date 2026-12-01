from core.functions.logging.logger import log_info


class IncrementalLearning:
    """
    Stage 16 — Incremental Learning Engine

    Purpose:
    - capture useful patterns from successful retrieval
    - prepare for future:
        • adaptive retrieval
        • source optimization
        • knowledge gap detection

    IMPORTANT RULES:
    - MUST be lightweight
    - MUST NOT trigger retrieval
    - MUST NOT block pipeline
    - MUST NOT rebuild knowledge base
    - ONLY store minimal signals

    This is NOT a full learning system yet.
    It is a signal collector for future stages.
    """

    MAX_ENTRIES = 200

    def __init__(self):
        self._store = []

    def update(self, query, chunks, techs=None, intent=None):
        try:
            if not isinstance(query, str) or not query.strip():
                return

            if not isinstance(chunks, (list, tuple)) or not chunks:
                return

            # ---------------------------
            # BUILD ENTRY (LIGHTWEIGHT)
            # ---------------------------
            entry = {
                "query": query.strip().lower(),
                "techs": list(techs) if isinstance(techs, (list, tuple, set)) else [],
                "intent": intent or "",
                "chunk_count": len(chunks),
                "avg_chunk_length": self._avg_length(chunks),
            }

            # ---------------------------
            # DEDUP (by query + intent)
            # ---------------------------
            for existing in self._store:
                if (
                    existing["query"] == entry["query"] and
                    existing["intent"] == entry["intent"]
                ):
                    return

            # ---------------------------
            # LIMIT SIZE
            # ---------------------------
            if len(self._store) >= self.MAX_ENTRIES:
                self._store.pop(0)

            self._store.append(entry)

            log_info(f"[INCREMENTAL_LEARNING] stored={len(self._store)}")

        except Exception:
            # never break pipeline
            pass

    def get_all(self):
        return list(self._store)

    # ---------------------------
    # HELPERS
    # ---------------------------

    def _avg_length(self, chunks):
        total = 0
        count = 0

        for c in chunks:
            if not isinstance(c, str):
                c = str(c or "")

            text = c.strip()
            if not text:
                continue

            total += len(text)
            count += 1

        if count == 0:
            return 0

        return int(total / count)