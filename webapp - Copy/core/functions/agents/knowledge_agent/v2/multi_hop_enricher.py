from core.functions.logging.logger import log_info


class MultiHopEnricher:
    """
    Stage 23 — Multi-Hop Enrichment

    Purpose:
    - chain related knowledge pieces
    - simulate reasoning steps

    RULES:
    - NO retrieval
    - NO recursion
    - single-pass only
    """

    def run(self, query, chunks):
        if not isinstance(chunks, (list, tuple)):
            return []

        if not isinstance(query, str):
            query = str(query or "")

        enriched = []

        for chunk in chunks:
            if not isinstance(chunk, str):
                chunk = str(chunk or "")

            text = chunk.strip()
            if not text:
                continue

            enriched.append(text)

            relation = self._infer_relation(query, text)

            if relation:
                enriched.append(relation)

        try:
            log_info(f"[MULTI_HOP] enriched={len(enriched)}")
        except Exception:
            pass

        return enriched

    # ----------------------------------------

    def _infer_relation(self, query, chunk):
        q = query.lower()
        c = chunk.lower()

        if "error" in q or "exception" in q:
            return "[Cause → likely incorrect usage or missing dependency]"

        if "optimize" in q or "performance" in q:
            return "[Optimization → consider caching or reducing complexity]"

        if "build" in q or "implement" in q:
            return "[Step → follow structured implementation pattern]"

        return ""