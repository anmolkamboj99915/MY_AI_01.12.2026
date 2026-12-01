from core.functions.logging.logger import log_info


class ConfidenceScorer:
    """
    Stage 14 — Knowledge Confidence Scorer

    Purpose:
    - estimate reliability of generated context
    - help future:
        • memory weighting
        • feedback loop
        • ranking improvements

    Rules:
    - NO external calls
    - NO heavy computation
    - deterministic scoring only
    """

    def run(self, query, context):
        if not isinstance(query, str):
            query = str(query or "")

        if not isinstance(context, str):
            context = str(context or "")

        if not context.strip():
            return 0.0

        query_terms = self._tokenize(query)
        context_terms = self._tokenize(context)

        # ---------------------------
        # 1. TERM COVERAGE
        # ---------------------------
        overlap = len(query_terms & context_terms)
        coverage_score = overlap / (len(query_terms) + 1)

        # ---------------------------
        # 2. LENGTH SIGNAL
        # ---------------------------
        token_count = len(context_terms)
        length_score = min(token_count / 300, 1.0)

        # ---------------------------
        # 3. STRUCTURE SIGNAL
        # ---------------------------
        structure_score = 0.0

        # meaningful structure: multiple lines AND ordered / bullet format
        lines = context.split("\n")

        if len(lines) > 2:
            structure_score += 0.1

        # detect structured patterns (steps / bullets)
        structured_hits = 0
        for line in lines:
            l = line.strip().lower()
            if l.startswith("step ") or l.startswith("- ") or l[:2].isdigit():
                structured_hits += 1

        if structured_hits >= 2:
            structure_score += 0.1

        # ---------------------------
        # FINAL SCORE
        # ---------------------------
        score = (
            (coverage_score * 0.6) +
            (length_score * 0.2) +
            (structure_score * 0.2)
        )

        score = round(min(score, 1.0), 3)

        try:
            log_info(f"[CONFIDENCE] → {score}")
        except Exception:
            pass

        return score

    # ---------------------------
    # HELPERS
    # ---------------------------
    def _tokenize(self, text):
        if not isinstance(text, str):
            text = str(text or "")

        text = text.lower()

        # align with QueryRewriter + RankingEngine
        for ch in [",", ".", "!", "?", ":", ";", "(", ")", "[", "]"]:
            text = text.replace(ch, " ")

        return set(text.split())