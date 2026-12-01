from core.functions.logging.logger import log_info, log_error


class RetrievalController:
    """
    Stage 30 — Retrieval Controller

    Purpose:
    - isolate retrieval logic from orchestrator
    - unify:
        • memory retrieval
        • multi-source retrieval
    - ensure clean, deduplicated chunk output

    Rules:
    - NO ranking
    - NO context building
    - NO enhancement logic
    """

    def __init__(self, retriever, knowledge_memory=None):
        self.retriever = retriever
        self.knowledge_memory = knowledge_memory

    # --------------------------------------------------
    # MAIN ENTRY
    # --------------------------------------------------

    def run(self, query, techs, sources):
        """
        Returns:
            list[str] → raw chunks
        """

        if not isinstance(query, str):
            query = str(query or "")

        # ---------------------------
        # 1. MEMORY RETRIEVAL (PRIORITY)
        # ---------------------------
        memory_chunks = self._get_memory_chunks(query)

        # ---------------------------
        # 2. EXTERNAL RETRIEVAL
        # ---------------------------
        retrieved_chunks = self._get_external_chunks(query, techs, sources)

        # ---------------------------
        # 3. MERGE + DEDUP
        # ---------------------------
        merged = self._merge_chunks(memory_chunks, retrieved_chunks)

        try:
            log_info(f"[RETRIEVAL_CONTROLLER] total_chunks={len(merged)}")
        except Exception:
            pass

        return merged

    # --------------------------------------------------
    # MEMORY
    # --------------------------------------------------

    def _get_memory_chunks(self, query):
        if not self.knowledge_memory:
            return []

        try:
            result = self.knowledge_memory.search(query)

            if isinstance(result, (list, tuple, set)):
                return list(result)

            if hasattr(result, "__iter__") and not isinstance(result, (str, bytes)):
                try:
                    return list(result)
                except Exception:
                    pass

        except Exception as e:
            log_error(f"[RETRIEVAL_CONTROLLER] memory failed → {e}")

        return []

    # --------------------------------------------------
    # EXTERNAL RETRIEVAL
    # --------------------------------------------------

    def _get_external_chunks(self, query, techs, sources):
        if not self.retriever:
            return []

        if isinstance(techs, set):
            techs = list(techs)
        elif not isinstance(techs, (list, tuple)):
            techs = [techs] if techs else []

        if isinstance(sources, set):
            sources = list(sources)
        elif not isinstance(sources, (list, tuple)):
            sources = [sources] if sources else []

        try:
            result = self.retriever.run(
                query=query,
                techs=techs,
                sources=sources
            )

            if isinstance(result, (list, tuple, set)):
                return list(result)

            if hasattr(result, "__iter__") and not isinstance(result, (str, bytes)):
                try:
                    return list(result)
                except Exception:
                    pass

        except Exception as e:
            log_error(f"[RETRIEVAL_CONTROLLER] external failed → {e}")

        return []

    # --------------------------------------------------
    # MERGE + DEDUP
    # --------------------------------------------------

    def _merge_chunks(self, memory_chunks, retrieved_chunks):
        seen = set()
        merged = []

        for c in list(memory_chunks) + list(retrieved_chunks):
            if not isinstance(c, str):
                c = str(c or "")

            text = c.strip()
            if not text:
                continue

            key = text.lower()

            if key in seen:
                continue

            seen.add(key)
            merged.append(text)

        return merged