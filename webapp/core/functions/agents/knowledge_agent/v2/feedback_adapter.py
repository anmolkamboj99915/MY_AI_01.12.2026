from core.functions.logging.logger import log_info


class FeedbackAdapter:
    """
    Stage 28 — Feedback Adapter

    Purpose:
    - inject feedback signals into chunks
    - bias knowledge based on past success/failure

    RULES:
    - no external calls
    - no mutation of original chunks
    """

    def run(self, chunks, feedback_entries):
        if not isinstance(chunks, (list, tuple)):
            return []

        if not isinstance(feedback_entries, (list, tuple)):
            return list(chunks)

        boosted = []

        for chunk in chunks:
            if not isinstance(chunk, str):
                chunk = str(chunk or "")

            text = chunk.strip()
            if not text:
                continue

            score = self._score(text, feedback_entries)

            boosted.append((score, text))

        ranked = sorted(boosted, key=lambda x: (-x[0], x[1]))

        result = [r[1] for r in ranked]

        try:
            log_info(f"[FEEDBACK_ADAPTER] ranked={len(result)}")
        except Exception:
            pass

        return result

    # ----------------------------------------

    def _score(self, chunk, feedback_entries):
        c = chunk.lower()
        score = 0

        for entry in feedback_entries:
            if not isinstance(entry, dict):
                continue

            q = entry.get("query", "")
            success = entry.get("success", False)

            tokens = [w for w in q.split() if len(w) > 3]

            if tokens and any(word in c for word in tokens):
                score += 2 if success else -2

        return score