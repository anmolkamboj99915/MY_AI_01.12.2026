from core.functions.logging.logger import log_info


class RankingEngine:
    """
    Stage 10 — Ranking Engine

    Purpose:
    - score retrieved chunks
    - prioritize most relevant ones
    - keep deterministic + fast (no embeddings yet)

    Rules:
    - NO retrieval here
    - NO external calls
    - NO heavy computation
    """

    def run(self, query, chunks):
        if not isinstance(query, str):
            query = str(query or "")

        if not isinstance(chunks, (list, tuple, set)):
            return []

        query_terms = self._tokenize(query)

        query_text_tokens = [
            w for w in query.lower().split()
            if len(w) > 2 or w in {"os", "id", "py"}
        ]

        scored = []

        for chunk in chunks:
            if not isinstance(chunk, str):
                chunk = str(chunk or "")

            text = chunk.strip()
            if not text:
                continue

            score = self._score_chunk(text, query_terms, query_text_tokens)

            scored.append((score, text))

        # sort by score DESC
        ranked = sorted(scored, key=lambda x: (-x[0], x[1]))

        # extract only text
        ranked_chunks = [item[1] for item in ranked]

        try:
            log_info(f"[RANKING] ranked={len(ranked_chunks)}")
        except Exception:
            pass

        return ranked_chunks

    # ---------------------------
    # INTERNAL HELPERS
    # ---------------------------

    def _tokenize(self, text):
        if not isinstance(text, str):
            text = str(text or "")

        text = text.lower()

        for ch in [",", ".", "!", "?", ":", ";", "(", ")", "[", "]"]:
            text = text.replace(ch, " ")

        words = text.split()

        # remove weak tokens
        filtered = [w for w in words if len(w) > 2 or w in {"os", "id", "py"}]

        return set(filtered)
    
    def _normalize_text(self, text):
        text = text.lower()

        for ch in [",", ".", "!", "?", ":", ";", "(", ")", "[", "]", "-"]:
            text = text.replace(ch, " ")

        return " ".join(text.split())

    def _score_chunk(self, chunk, query_terms, query_tokens):
        chunk_terms = self._tokenize(chunk)

        # ---------------------------
        # 1. TERM OVERLAP (MAIN SIGNAL)
        # ---------------------------
        overlap = len(query_terms & chunk_terms)

        # phrase boost (preserve real query order)
        chunk_lower = chunk.lower()
        phrase_bonus = 0

        # exact phrase (true query order)
        normalized_chunk = self._normalize_text(chunk)

        if query_tokens:
            query_text = " ".join(query_tokens)

            if query_text in normalized_chunk:
                phrase_bonus = 1.5
            else:
                for i in range(len(query_tokens) - 1):
                    pair = query_tokens[i] + " " + query_tokens[i + 1]
                    if pair in normalized_chunk:
                        phrase_bonus = 0.8
                        break

        # ---------------------------
        # 2. COVERAGE RATIO
        # ---------------------------
        coverage = overlap / max(len(query_terms), 1)

        # ---------------------------
        # 3. LENGTH PENALTY (avoid huge noise blocks)
        # ---------------------------
        length_penalty = min(len(chunk) / 800, 2)  # capped

        # ---------------------------
        # FINAL SCORE
        # ---------------------------
        t = chunk_lower
        is_code = (
            "def " in t or
            "class " in t or
            "import " in t or
            "return " in t or
            any(sym in chunk for sym in ["==", "!=", "+=", "-=", "*=", "/="]) or
            "(" in chunk and ")" in chunk and "def " in t
        )

        code_bonus = 1.2 if is_code else 0

        # FINAL SCORE
        score = (overlap * 2) + coverage + phrase_bonus + code_bonus - (0.3 * length_penalty)

        return score
    