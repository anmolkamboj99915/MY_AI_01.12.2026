from core.functions.logging.logger import log_info


class KnowledgeCompressor:
    """
    Stage 22 — Knowledge Compression

    Purpose:
    - reduce chunk size
    - remove redundancy
    - keep high-signal lines only

    RULES:
    - NO LLM
    - NO retrieval
    - deterministic only
    """

    MAX_LINES = 20
    MAX_LINE_LENGTH = 300

    def run(self, chunks):
        if not isinstance(chunks, (list, tuple)):
            return []

        compressed = []
        seen = set()

        for chunk in chunks:
            if not isinstance(chunk, str):
                chunk = str(chunk or "")

            lines = chunk.split("\n")

            for line in lines:
                clean = line.strip()

                if not clean:
                    continue

                key = clean.lower()

                if key in seen:
                    continue

                seen.add(key)

                if len(clean) > self.MAX_LINE_LENGTH:
                    clean = clean[:self.MAX_LINE_LENGTH]

                compressed.append(clean)

                if len(compressed) >= self.MAX_LINES:
                    break

            if len(compressed) >= self.MAX_LINES:
                break

        try:
            log_info(f"[KNOWLEDGE_COMPRESSOR] lines={len(compressed)}")
        except Exception:
            pass
        
        if not compressed and chunks:
            return list(chunks)[:5]

        return compressed