from core.functions.logging.logger import log_info


class KnowledgeValidator:
    """
    Stage 27 — Knowledge Validation Layer

    Purpose:
    - filter invalid / low-quality knowledge
    - prevent hallucination amplification
    - ensure only useful chunks pass

    RULES:
    - NO modification of chunks
    - ONLY filter (keep/drop)
    - deterministic only
    """

    MIN_LENGTH = 20
    MAX_REPETITION_RATIO = 0.6

    INVALID_PATTERNS = [
        "lorem ipsum",
        "dummy text",
        "placeholder",
        "todo",
        "fixme",
        "unknown",
        "undefined"
    ]

    def run(self, chunks):
        if not isinstance(chunks, (list, tuple)):
            return []

        valid_chunks = []

        for chunk in chunks:
            if not isinstance(chunk, str):
                chunk = str(chunk or "")

            text = chunk.strip()
            if not text:
                continue

            if not self._is_valid(text):
                continue

            valid_chunks.append(text)

        try:
            log_info(f"[KNOWLEDGE_VALIDATOR] valid={len(valid_chunks)}")
        except Exception:
            pass

        return valid_chunks

    # ----------------------------------------

    def _is_valid(self, text):
        t = text.lower()

        # ---------------------------
        # 1. LENGTH CHECK
        # ---------------------------
        if len(t) < self.MIN_LENGTH:
            return False

        # ---------------------------
        # 2. INVALID PATTERN FILTER
        # ---------------------------
        for pattern in self.INVALID_PATTERNS:
            if pattern in t:
                return False

        # ---------------------------
        # 3. REPETITION CHECK
        # ---------------------------
        words = t.split()

        if len(words) > 10:
            unique_ratio = len(set(words)) / len(words)

            if unique_ratio < self.MAX_REPETITION_RATIO:
                return False

        # ---------------------------
        # 4. BASIC STRUCTURE SIGNAL
        # ---------------------------
        if not any(x in t for x in [" ", ".", ":", "-", "_"]):
            return False

        return True