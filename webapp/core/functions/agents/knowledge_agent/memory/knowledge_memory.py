from core.functions.logging.logger import log_info


class KnowledgeMemory:
    """
    Stage 12 — Knowledge Memory

    Purpose:
    - store successful knowledge retrievals
    - allow reuse in future stages
    - keep lightweight (no DB yet)

    Storage format:
    [
        {
            "query": "...",
            "techs": [...],
            "intent": "...",
            "result": "...",
            "confidence": 0.85
        }
    ]
    """

    MAX_ENTRIES = 100

    def __init__(self):
        self._memory = []

    def store(self, query, techs, intent, result, confidence=None):
        try:
            if not isinstance(query, str) or not query.strip():
                return

            if not isinstance(result, str) or not result.strip():
                return

            entry = {
                "query": query.strip().lower(),
                "techs": sorted(list(set(techs))) if isinstance(techs, (list, tuple, set)) else [],
                "intent": intent or "",
                "result": result.strip(),
                "confidence": confidence if isinstance(confidence, (int, float)) else None,
            }

            # ---------------------------
            # DEDUP (by query + result)
            # ---------------------------
            for existing in self._memory:
                if (
                    existing["query"] == entry["query"] and
                    existing["result"] == entry["result"] and
                    existing["intent"] == entry["intent"] and
                    existing["techs"] == entry["techs"]
                ):
                    return

            # ---------------------------
            # LIMIT SIZE
            # ---------------------------
            if len(self._memory) >= self.MAX_ENTRIES:
                self._memory.pop(0)

            self._memory.append(entry)

            log_info(f"[KNOWLEDGE_MEMORY] stored → {len(self._memory)} entries")

        except Exception:
            pass

    def search(self, query):
        """
        Basic retrieval (Stage 12 — simple matching)

        Future:
        - replace with embedding search
        """

        if not isinstance(query, str):
            query = str(query or "")

        query = query.lower()

        results = []

        tokens = [q for q in query.split() if len(q) > 3]

        for entry in self._memory:
            if query in entry["query"] or any(q in entry["query"] for q in tokens):
                results.append(
                    (
                        entry["confidence"] if isinstance(entry.get("confidence"), (int, float)) else 0,
                        entry["result"]
                    )
                )

        # sort by confidence DESC
        results = sorted(results, key=lambda x: x[0], reverse=True)

        # return only text
        return [r[1] for r in results]

    def get_all(self):
        return list(self._memory)